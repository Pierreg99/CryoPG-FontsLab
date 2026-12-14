// Copy a licensed font as app/src/main/res/font/sample.ttf.
// Android Jetpack Compose integration example; requires an existing Compose app.
package it.cryopg.fontsample

import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily

@Composable
fun FontSample() {
    Text("CryoPG FontsLab", fontFamily = FontFamily(Font(R.font.sample)))
}
