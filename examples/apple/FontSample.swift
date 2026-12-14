// Add the font to the app target and configure UIAppFonts where required.
// Replace Sample-Regular with the actual PostScript name.
import SwiftUI

struct FontSample: View {
    var body: some View {
        Text("CryoPG FontsLab").font(.custom("Sample-Regular", size: 32, relativeTo: .title))
    }
}
