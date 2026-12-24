import SwiftUI

/// A friend standing on its pedestal in front of its place, breathing gently and
/// squishing when tapped. See docs/SPEC.md §4.7 for the motion values.
struct PlushieStage: View {
    let design: PlushieDesign
    /// Shown on a tag at the foot of the pedestal when not nil.
    var nameTag: String?
    /// Change this value to make the friend do a little bounce, e.g. when it is chosen.
    var attention = 0
    /// Called after the friend is tapped, e.g. to play a giggle.
    var onTap: () -> Void = {}

    @Environment(\.catalog) private var catalog
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @State private var isBreathingIn = false
    @State private var squishCount = 0

    var body: some View {
        GeometryReader { geometry in
            let size = geometry.size
            // The plush is as tall as fits, leaving room above for hats and below for the pedestal.
            let plushHeight = min(size.height * 0.84, size.width * 0.92 / Artboard.aspectRatio)
            let plushWidth = plushHeight * Artboard.aspectRatio
            // Where the artboard's ground line lands inside the plush frame.
            let groundInset = plushHeight * (1 - Artboard.groundLine / Artboard.height)
            let bottomMargin = size.height * 0.08

            ZStack(alignment: .bottom) {
                place
                    .frame(width: size.width, height: size.height)
                    .clipped()

                Pedestal()
                    .frame(width: plushWidth * 0.78, height: plushWidth * 0.2)
                    // Centre the pedestal's top face on the ground line.
                    .padding(.bottom, bottomMargin + groundInset - plushWidth * 0.138)

                PlushieView(design: design)
                    .frame(width: plushWidth, height: plushHeight)
                    .scaleEffect(x: 1, y: isBreathingIn ? 1.012 : 1, anchor: .bottom)
                    .phaseAnimator([false, true], trigger: squishCount) { view, isSquished in
                        let amount = isSquished ? 0.08 * design.fluff.squishAmplitude : 0
                        view.scaleEffect(
                            x: 1 + amount,
                            y: 1 - amount,
                            anchor: UnitPoint(x: 0.5, y: Artboard.groundLine / Artboard.height)
                        )
                    } animation: { isSquished in
                        isSquished ? .easeOut(duration: 0.1) : .spring(response: 0.35, dampingFraction: 0.45)
                    }
                    .padding(.bottom, bottomMargin)
                    .contentShape(Rectangle())
                    .onTapGesture {
                        if !reduceMotion { squishCount += 1 }
                        onTap()
                    }

                if let nameTag, !nameTag.isEmpty {
                    NameTag(name: nameTag, size: max(18, min(30, plushWidth * 0.075)))
                        .padding(.bottom, max(4, bottomMargin - plushWidth * 0.085))
                        .transition(.scale.combined(with: .opacity))
                }
            }
        }
        .clipped()
        .onChange(of: attention) {
            if !reduceMotion { squishCount += 1 }
        }
        .onAppear {
            guard !reduceMotion else { return }
            withAnimation(.easeInOut(duration: 2.4).repeatForever(autoreverses: true)) {
                isBreathingIn = true
            }
        }
    }

    @ViewBuilder private var place: some View {
        if let asset = (catalog.place(design.placeID) ?? catalog.place(PlushieDesign.defaultPlaceID))?.asset {
            Image(asset)
                .resizable()
                .scaledToFill()
                .accessibilityHidden(true)
        } else {
            Theme.cream
        }
    }
}

/// The round wooden stand the friend is displayed on, with a soft shadow where it stands.
private struct Pedestal: View {
    var body: some View {
        GeometryReader { geometry in
            let width = geometry.size.width
            let height = geometry.size.height
            let faceHeight = height * 0.62
            ZStack(alignment: .top) {
                // Side of the pedestal: a bottom ellipse joined to the top by a rectangle.
                Ellipse()
                    .fill(Theme.woodDark)
                    .frame(width: width, height: faceHeight)
                    .offset(y: height - faceHeight)
                Rectangle()
                    .fill(Theme.woodDark)
                    .frame(width: width, height: height - faceHeight)
                    .offset(y: faceHeight / 2)
                // Top face.
                Ellipse()
                    .fill(Theme.woodLight)
                    .frame(width: width, height: faceHeight)
                // Contact shadow under the feet.
                Ellipse()
                    .fill(Theme.cocoa.opacity(0.18))
                    .frame(width: width * 0.62, height: faceHeight * 0.42)
                    .offset(y: faceHeight * 0.29)
            }
        }
        .accessibilityHidden(true)
    }
}

#Preview {
    let catalog = CatalogLoader.loadBundled()
    PlushieStage(design: PlushieDesign(animalID: catalog.animals.first?.id ?? ""), nameTag: "Biscuit")
        .environment(\.catalog, catalog)
}
