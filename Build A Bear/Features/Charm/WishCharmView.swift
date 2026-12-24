import SwiftUI

/// S4 — the Wish Charm. She picks one of six charms; it glows, sinks into the friend's
/// tummy, and the friend does a happy hop. Skipping is fine. See docs/SPEC.md §2.2.
struct WishCharmView: View {
    let friend: SavedFriend

    @Environment(AppRouter.self) private var router
    @Environment(FriendStore.self) private var store
    @Environment(\.catalog) private var catalog
    @Environment(SoundPlayer.self) private var sound: SoundPlayer?

    @State private var selectedID: String?
    @State private var dropCount = 0
    @State private var attention = 0

    init(friend: SavedFriend) {
        self.friend = friend
        _selectedID = State(initialValue: friend.design?.charmID)
    }

    private var selected: Charm? {
        selectedID.flatMap(catalog.charm)
    }

    var body: some View {
        AdaptiveSplit(primaryFraction: 0.58) { _ in
            ZStack(alignment: .top) {
                PlushieStage(
                    design: friend.design(in: catalog),
                    attention: attention,
                    tummyOverlay: AnyView(CharmDrop(asset: selected?.asset, trigger: dropCount))
                ) {
                    sound?.play(.giggle)
                }
                HStack(alignment: .top) {
                    BackButton()
                    Spacer()
                    StepStones(current: .wish)
                    Spacer()
                    Color.clear.frame(width: 76, height: 76)
                }
                .padding(16)
            }
        } secondary: { _ in
            tray
        }
        .background(Theme.cream.ignoresSafeArea())
    }

    private var tray: some View {
        VStack(spacing: 20) {
            Spacer(minLength: 0)
            Text("Make a wish!")
                .font(Theme.font(34))
                .foregroundStyle(Theme.cocoa)

            LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 16), count: 3), spacing: 16) {
                ForEach(catalog.charms) { charm in
                    charmButton(charm)
                }
            }
            .frame(maxWidth: 400)

            BigButton(title: "Next", systemImage: "arrow.right", tint: Theme.mint) {
                router.show(.dressing(friend.id))
            }
            .accessibilityIdentifier("charm.next")
            Spacer(minLength: 0)
        }
        .padding(24)
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(Theme.cream)
    }

    private func charmButton(_ charm: Charm) -> some View {
        let isOn = charm.id == selectedID
        return Button {
            choose(charm)
        } label: {
            Image(charm.asset)
                .resizable()
                .scaledToFit()
                .padding(14)
                .frame(maxWidth: .infinity)
                .aspectRatio(1, contentMode: .fit)
                .background(isOn ? Theme.cream : Theme.peach, in: .rect(cornerRadius: Theme.Metrics.cornerRadius))
                .overlay(
                    RoundedRectangle(cornerRadius: Theme.Metrics.cornerRadius)
                        .strokeBorder(isOn ? Theme.bubblegum : .white, lineWidth: isOn ? 7 : 4)
                )
                .overlay(alignment: .topTrailing) {
                    if isOn {
                        Image(systemName: "checkmark")
                            .font(.system(size: 17, weight: .black))
                            .foregroundStyle(.white)
                            .frame(width: 34, height: 34)
                            .background(Theme.berry, in: .circle)
                            .overlay(Circle().strokeBorder(.white, lineWidth: 3))
                            .offset(x: 6, y: -6)
                    }
                }
        }
        .buttonStyle(SquishButtonStyle())
        .accessibilityIdentifier("charm.\(charm.id)")
        .accessibilityLabel(charm.name)
        .accessibilityAddTraits(isOn ? .isSelected : [])
    }

    /// Tapping a charm chooses it; tapping the chosen one again takes the wish back.
    private func choose(_ charm: Charm) {
        var design = friend.design(in: catalog)
        if selectedID == charm.id {
            selectedID = nil
            sound?.play(.unequip)
        } else {
            selectedID = charm.id
            dropCount += 1
            sound?.play(.sparkle)
            Task {
                // Hop once the charm has sunk in.
                try? await Task.sleep(for: .seconds(0.9))
                attention += 1
            }
        }
        design.charmID = selectedID
        store.update(friend, design: design)
    }
}

/// The charm arriving on the tummy: it drops in, glows, then sinks into the fluff.
private struct CharmDrop: View {
    let asset: String?
    let trigger: Int

    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    private struct Pose {
        var opacity = 0.0
        var scale = 1.6
        var rise = 150.0
        var glow = 0.0
    }

    var body: some View {
        if let asset, !reduceMotion {
            // Copied to a local because the keyframe closure below runs off the main actor.
            let glowColor = Theme.sunshine
            ZStack {
                Circle()
                    .fill(Theme.sunshine)
                    .frame(width: 170, height: 170)
                    .blur(radius: 18)
                Image(asset)
                    .resizable()
                    .scaledToFit()
                    .frame(width: 110, height: 110)
            }
            .keyframeAnimator(initialValue: Pose(), trigger: trigger) { view, pose in
                view
                    .scaleEffect(pose.scale)
                    .offset(y: -pose.rise)
                    .opacity(pose.opacity)
                    .background {
                        Circle()
                            .fill(glowColor.opacity(0.7 * pose.glow))
                            .frame(width: 240, height: 240)
                            .blur(radius: 30)
                    }
            } keyframes: { _ in
                KeyframeTrack(\.opacity) {
                    LinearKeyframe(1, duration: 0.12)
                    LinearKeyframe(1, duration: 0.58)
                    LinearKeyframe(0, duration: 0.25)
                }
                KeyframeTrack(\.rise) {
                    SpringKeyframe(0, duration: 0.45, spring: Spring(response: 0.4, dampingRatio: 0.6))
                }
                KeyframeTrack(\.scale) {
                    CubicKeyframe(1, duration: 0.45)
                    CubicKeyframe(1.12, duration: 0.2)
                    CubicKeyframe(0.2, duration: 0.3)
                }
                KeyframeTrack(\.glow) {
                    LinearKeyframe(0, duration: 0.4)
                    CubicKeyframe(1, duration: 0.25)
                    CubicKeyframe(0, duration: 0.45)
                }
            }
            .allowsHitTesting(false)
            .accessibilityHidden(true)
        }
    }
}

#Preview {
    let store = FriendStore(inMemory: true)
    let friend = store.createDraft(animalID: CatalogLoader.loadBundled().animals.first?.id ?? "")
    WishCharmView(friend: friend)
        .previewEnvironment(store: store)
}
