package it.cryopg.fontslab;
import android.app.Activity;
import android.content.Intent;
import android.graphics.Typeface;
import android.os.Bundle;
import android.widget.*;
import java.io.*;
public class MainActivity extends Activity {
    private static final int PICK=42;
    private static final long LIMIT=32L*1024*1024;
    private EditText preview;
    private TextView status;
    private int revision;
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout layout=new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setPadding(24,24,24,24);
        Button pick=new Button(this); pick.setText("Open trusted TTF/OTF");
        status=new TextView(this); status.setText("Local preview only");
        preview=new EditText(this); preview.setText("CryoPG — Grüße — 日本語 — العربية"); preview.setTextSize(28);
        Button reset=new Button(this); reset.setText("Reset");
        pick.setOnClickListener(v -> {
            Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);
            i.setType("*/*"); i.addCategory(Intent.CATEGORY_OPENABLE);
            startActivityForResult(i,PICK);
        });
        reset.setOnClickListener(v -> { revision++; preview.setTypeface(Typeface.DEFAULT); status.setText("Reset"); });
        layout.addView(pick); layout.addView(reset); layout.addView(status); layout.addView(preview);
        ScrollView scroll=new ScrollView(this); scroll.addView(layout); setContentView(scroll);
    }
    @Override protected void onActivityResult(int request,int result,Intent data) {
        super.onActivityResult(request,result,data);
        if(request!=PICK||result!=RESULT_OK||data==null||data.getData()==null)return;
        final int current=++revision;
        status.setText("Reading font…");
        final android.net.Uri uri=data.getData();
        new Thread(() -> {
            File tmp=null;
            try {
                tmp=File.createTempFile("font-", ".sfnt",getCacheDir());
                try(InputStream in=getContentResolver().openInputStream(uri); OutputStream out=new FileOutputStream(tmp)){
                    if(in==null)throw new IOException("Cannot read document");
                    byte[] b=new byte[8192]; int n; long total=0;
                    while((n=in.read(b))!=-1){total+=n;if(total>LIMIT)throw new IOException("Font exceeds 32 MiB");out.write(b,0,n);}
                }
                try(DataInputStream in=new DataInputStream(new FileInputStream(tmp))){
                    int magic=in.readInt();if(magic!=0x00010000&&magic!=0x4F54544F)throw new IOException("Not TTF/OTF");
                }
                Typeface face=Typeface.createFromFile(tmp);
                runOnUiThread(() -> {if(!isFinishing()&&!isDestroyed()&&revision==current){preview.setTypeface(face);status.setText("Loaded locally");}});
            } catch(Exception e){runOnUiThread(() -> {if(!isFinishing()&&!isDestroyed()&&revision==current)status.setText("Could not load font");});}
            finally{if(tmp!=null)tmp.delete();}
        }).start();
    }
}
