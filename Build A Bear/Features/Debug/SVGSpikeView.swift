#if DEBUG
import SwiftUI

/// WP-01 spike: shows the `spike-svg-subset` asset, which uses every element in the allowed
/// SVG subset (docs/SPEC.md §4.5), at several sizes. Launch with `-svgSpike` to see it.
/// Keep it as a quick check when an artist wants to know whether a feature renders.
struct SVGSpikeView: View {
    var body: some View {
        ScrollView {
            VStack(spacing: 24) {
                Text("SVG subset spike")
                    .font(Theme.font(28))
                    .foregroundStyle(Theme.cocoa)
                ForEach([120.0, 400.0, 860.0], id: \.self) { width in
                    Image("spike-svg-subset")
                        .resizable()
                        .aspectRatio(800.0 / 600.0, contentMode: .fit)
                        .frame(width: width)
                        .border(Theme.cocoa.opacity(0.2))
                }
            }
            .padding(24)
            .frame(maxWidth: .infinity)
        }
        .background(Theme.cream)
    }
}

#Preview {
    SVGSpikeView()
}
#endif
