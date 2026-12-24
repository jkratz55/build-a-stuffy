import SwiftUI

/// A friend standing on its pedestal in front of its place. It breathes gently, reacts
/// when tapped, and can hop, sparkle or droop on request. Motion values: docs/SPEC.md §4.7.
struct PlushieStage: View {
    let design: PlushieDesign
    /// Shown on a tag at the foot of the pedestal when not nil.
    var nameTag: String?
    /// The friend's own name, spoken as part of its description ("Biscuit the Honey Bear").
    /// Leave nil when the tag shows something else, such as the kind of animal.
    var friendName: String?
    /// Change this value to make the friend hop and wiggle, e.g. when it is chosen.
    var attention = 0
    /// Change this value to throw sparkles around the friend, e.g. when something is put on.
    var sparkle = 0
    /// 0 is a normal friend; 1 is completely unstuffed and floppy (the Fluff Station).
    var floppiness: Double = 0
    /// When true a tap plays a random reaction (squish, hop or wiggle) instead of always squishing.
    var isPlayful = false
    /// Drawn on the friend's tummy, e.g. a wish charm sinking in.
    var tummyOverlay: AnyView?
    /// Called after the friend is tapped, e.g. to play a squeak.
    var onTap: () -> Void = {}

    @Environment(\.catalog) private var catalog
    @Environment(\.motionReduced) private var reduceMotion
    @State private var isBreathingIn = false
    @State private var move = Move.squish(1)
    @State private var moveCount = 0

    /// One reaction: how far to squish, how high to hop, how far to tilt.
    private struct Move: Equatable {
        var squish: Double = 0   // fraction wider and shorter
        var lift: Double = 0     // fraction of the friend's height
        var tilt: Double = 0     // degrees

        static func squish(_ amplitude: Double) -> Move { Move(squish: 0.08 * amplitude) }
        static let hop = Move(squish: 0.03, lift: 0.045)
        static let wiggle = Move(tilt: 4)
        /// A hop that ends in a wiggle: "pick me!".
        static let greeting = Move(squish: 0.03, lift: 0.045, tilt: 4)
    }

    private struct Pose {
        var scaleX = 1.0
        var scaleY = 1.0
        var lift = 0.0
        var tilt = 0.0
    }

    /// The point on the plush frame where the feet meet the ground.
    private static let ground = UnitPoint(x: 0.5, y: Artboard.groundLine / Artboard.height)
    /// The middle of the tummy on the artboard, as a fraction of the plush frame.
    private static let tummy = UnitPoint(x: 0.5, y: 960 / Artboard.height)

    var body: some View {
        GeometryReader { geometry in
            let size = geometry.size
            // The plush is as tall as fits, leaving room above for hats and below for the pedestal.
            let plushHeight = min(size.height * 0.84, size.width * 0.92 / Artboard.aspectRatio)
            let plushWidth = plushHeight * Artboard.aspectRatio
            // Where the artboard's ground line lands inside the plush frame.
            let groundInset = plushHeight * (1 - Artboard.groundLine / Artboard.height)
            let bottomMargin = size.height * 0.08
            // Copied to a local because the keyframe closure below runs off the main actor.
            let ground = Self.ground

            ZStack(alignment: .bottom) {
                place
                    .frame(width: size.width, height: size.height)
                    .clipped()

                Pedestal()
                    .frame(width: plushWidth * 0.78, height: plushWidth * 0.2)
                    // Centre the pedestal's top face on the ground line.
                    .padding(.bottom, bottomMargin + groundInset - plushWidth * 0.138)

                PlushieView(design: design, friendName: friendName)
                    .overlay {
                        if let tummyOverlay {
                            tummyOverlay
                                .position(x: plushWidth * Self.tummy.x, y: plushHeight * Self.tummy.y)
                        }
                    }
                    .frame(width: plushWidth, height: plushHeight)
                    // Unstuffed: thin, drooping and a little washed out.
                    .saturation(1 - 0.15 * floppiness)
                    .scaleEffect(x: 1 - 0.45 * floppiness, y: 1 - 0.06 * floppiness, anchor: Self.ground)
                    .rotationEffect(.degrees(-6 * floppiness), anchor: Self.ground)
                    .scaleEffect(x: 1, y: isBreathingIn ? 1.012 : 1, anchor: .bottom)
                    .keyframeAnimator(initialValue: Pose(), trigger: moveCount) { view, pose in
                        view
                            .scaleEffect(x: pose.scaleX, y: pose.scaleY, anchor: ground)
                            .rotationEffect(.degrees(pose.tilt), anchor: ground)
                            .offset(y: -pose.lift * plushHeight)
                    } keyframes: { _ in
                        KeyframeTrack(\.scaleX) {
                            CubicKeyframe(1 + move.squish, duration: 0.1)
                            SpringKeyframe(1, duration: 0.55, spring: Spring(response: 0.35, dampingRatio: 0.45))
                        }
                        KeyframeTrack(\.scaleY) {
                            CubicKeyframe(1 - move.squish, duration: 0.1)
                            SpringKeyframe(1, duration: 0.55, spring: Spring(response: 0.35, dampingRatio: 0.45))
                        }
                        KeyframeTrack(\.lift) {
                            CubicKeyframe(move.lift, duration: 0.18)
                            CubicKeyframe(0, duration: 0.16)
                            CubicKeyframe(move.lift * 0.35, duration: 0.1)
                            CubicKeyframe(0, duration: 0.1)
                        }
                        KeyframeTrack(\.tilt) {
                            // The wiggle comes after the hop has landed.
                            LinearKeyframe(0, duration: move.lift > 0 ? 0.5 : 0.01)
                            CubicKeyframe(move.tilt, duration: 0.1)
                            CubicKeyframe(-move.tilt, duration: 0.14)
                            CubicKeyframe(move.tilt * 0.6, duration: 0.12)
                            CubicKeyframe(0, duration: 0.12)
                        }
                    }
                    .overlay {
                        SparkleBurst(trigger: sparkle)
                            .frame(width: plushWidth * 1.25, height: plushHeight * 0.9)
                    }
                    .padding(.bottom, bottomMargin)
                    .contentShape(Rectangle())
                    .onTapGesture(perform: react)
                    .accessibilityHint(Text("Double tap to play"))
                    .accessibilityAction(.default, react)

                if let nameTag, !nameTag.isEmpty {
                    NameTag(name: nameTag, size: max(18, min(30, plushWidth * 0.075)))
                        // Already spoken as part of the friend's description.
                        .accessibilityHidden(friendName != nil)
                        .padding(.bottom, max(4, bottomMargin - plushWidth * 0.085))
                        .transition(.scale.combined(with: .opacity))
                }
            }
        }
        .clipped()
        .onChange(of: attention) {
            play(.greeting)
        }
        .onAppear {
            guard !reduceMotion else { return }
            withAnimation(.easeInOut(duration: 2.4).repeatForever(autoreverses: true)) {
                isBreathingIn = true
            }
        }
    }

    private func react() {
        play(isPlayful ? randomReaction() : .squish(design.fluff.squishAmplitude))
        onTap()
    }

    private func play(_ newMove: Move) {
        guard !reduceMotion else { return }
        move = newMove
        moveCount += 1
    }

    private func randomReaction() -> Move {
        [.squish(design.fluff.squishAmplitude), .hop, .wiggle].randomElement() ?? .hop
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
    PlushieStage(design: PlushieDesign(animalID: catalog.animals.first?.id ?? ""), nameTag: "Biscuit", isPlayful: true)
        .environment(\.catalog, catalog)
}
