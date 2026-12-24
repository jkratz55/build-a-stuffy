import SwiftUI

/// S3 — the Fluff Station. The friend starts flat and floppy; holding (or tapping) the pump
/// blows fluff in until it is Soft, Cuddly or Firm. See docs/SPEC.md §2.2.
struct FluffStationView: View {
    let friend: SavedFriend

    @Environment(AppRouter.self) private var router
    @Environment(FriendStore.self) private var store
    @Environment(\.catalog) private var catalog
    @Environment(SoundPlayer.self) private var sound: SoundPlayer?

    /// How full the friend is, 0–1. Kept while this screen stays in the stack, so coming
    /// back from the next step does not flatten the friend again.
    @State private var progress = 0.0
    @State private var isPumping = false
    @State private var pumpTask: Task<Void, Never>?

    /// Each press adds a puff at once, so quick taps work as well as holding.
    private static let puffPerPress = 0.1
    /// Holding fills the rest: about three seconds from empty to full.
    private static let fillPerSecond = 0.3

    private var level: FluffLevel? {
        FluffLevel.level(forProgress: progress)
    }

    private var design: PlushieDesign {
        var design = friend.design(in: catalog)
        design.fluff = level ?? .soft
        return design
    }

    var body: some View {
        AdaptiveSplit(primaryFraction: 0.6) { _ in
            ZStack(alignment: .top) {
                PlushieStage(design: design, floppiness: 1 - progress) {
                    sound?.play(.giggle)
                }
                FluffPuffs(isActive: isPumping)
                HStack(alignment: .top) {
                    BackButton()
                    Spacer()
                    StepStones(current: .fluff)
                    Spacer()
                    Color.clear.frame(width: 76, height: 76)
                }
                .padding(16)
            }
        } secondary: { _ in
            controls
        }
        .background(Theme.cream.ignoresSafeArea())
        .onDisappear(perform: stopPumping)
    }

    private var controls: some View {
        VStack(spacing: 22) {
            Spacer(minLength: 0)
            FluffMeter(progress: progress)
                .frame(maxWidth: 420)

            pump

            BigButton(title: "Next", systemImage: "arrow.right", tint: Theme.mint, action: next)
                .accessibilityIdentifier("fluff.next")
                // Stays in the layout so the pump does not jump when it appears.
                .opacity(level == nil ? 0 : 1)
                .disabled(level == nil)
                .animation(.spring(response: 0.3, dampingFraction: 0.7), value: level == nil)
            Spacer(minLength: 0)
        }
        .padding(24)
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(Theme.cream)
    }

    private var pump: some View {
        Image(systemName: "wind")
            .font(.system(size: 62, weight: .heavy))
            .foregroundStyle(Theme.cocoa)
            .frame(width: 150, height: 150)
            .background(Theme.bubblegum, in: .circle)
            .overlay(Circle().strokeBorder(.white, lineWidth: 7))
            .shadow(color: Theme.cocoa.opacity(0.25), radius: 8, y: 5)
            .scaleEffect(isPumping ? 0.9 : 1)
            .animation(.spring(response: 0.25, dampingFraction: 0.55), value: isPumping)
            .contentShape(.circle)
            .gesture(
                DragGesture(minimumDistance: 0)
                    .onChanged { _ in startPumping() }
                    .onEnded { _ in stopPumping() }
            )
            .accessibilityElement()
            .accessibilityIdentifier("fluff.pump")
            .accessibilityLabel(Text("Pump fluff"))
            .accessibilityValue(Text(level?.title ?? "Flat"))
            .accessibilityAddTraits(.isButton)
            // VoiceOver cannot hold, so one activation adds a whole zone.
            .accessibilityAction { progress = min(1, progress + FluffLevel.softThreshold + 0.01) }
    }

    private func startPumping() {
        guard !isPumping else { return }
        isPumping = true
        progress = min(1, progress + Self.puffPerPress)
        sound?.startLoop(.fluff)
        pumpTask = Task {
            // Fill by the time that has really passed, so a busy device fills just as fast.
            var last = Date.now
            while !Task.isCancelled, progress < 1 {
                try? await Task.sleep(for: .milliseconds(33))
                guard !Task.isCancelled else { return }
                let now = Date.now
                progress = min(1, progress + Self.fillPerSecond * now.timeIntervalSince(last))
                last = now
            }
        }
    }

    private func stopPumping() {
        guard isPumping else { return }
        isPumping = false
        pumpTask?.cancel()
        pumpTask = nil
        sound?.stopLoop(.fluff)
    }

    private func next() {
        stopPumping()
        store.update(friend, design: design)
        router.show(.charm(friend.id))
    }
}

/// The three-zone meter: Soft, Cuddly, Firm.
private struct FluffMeter: View {
    let progress: Double

    private let zones: [(level: FluffLevel, start: Double, end: Double, color: Color)] = [
        (.soft, FluffLevel.softThreshold, FluffLevel.cuddlyThreshold, Theme.sky),
        (.cuddly, FluffLevel.cuddlyThreshold, FluffLevel.firmThreshold, Theme.bubblegum),
        (.firm, FluffLevel.firmThreshold, 1, Theme.sunshine),
    ]

    var body: some View {
        let current = FluffLevel.level(forProgress: progress)
        VStack(spacing: 10) {
            GeometryReader { geometry in
                let width = geometry.size.width
                ZStack(alignment: .leading) {
                    // Zones, shown faintly until the fluff reaches them.
                    HStack(spacing: 0) {
                        Theme.peach.frame(width: width * FluffLevel.softThreshold)
                        ForEach(zones, id: \.level) { zone in
                            zone.color.opacity(0.35).frame(width: width * (zone.end - zone.start))
                        }
                    }
                    // The fluff itself.
                    (zones.last { progress >= $0.start }?.color ?? Theme.woodLight)
                        .frame(width: width * progress)
                }
                .clipShape(.capsule)
                .overlay(Capsule().strokeBorder(.white, lineWidth: 5))
            }
            .frame(height: 44)

            // A picture and a word under each zone. Firm is a narrow zone at the very end,
            // so its label hugs the right edge instead of being centred on it; that keeps
            // it clear of "Cuddly" even at the largest text size.
            GeometryReader { geometry in
                ForEach(zones, id: \.level) { zone in
                    let isLast = zone.level == zones.last?.level
                    VStack(spacing: 2) {
                        Image(systemName: zone.level.systemImage)
                            .font(.system(size: 24, weight: .heavy))
                        Text(zone.level.title)
                            .themeFont(16)
                            .lineLimit(1)
                            .fixedSize()
                    }
                    .foregroundStyle(Theme.cocoa.opacity(current == zone.level ? 1 : 0.4))
                    .scaleEffect(current == zone.level ? 1.15 : 1, anchor: isLast ? .trailing : .center)
                    .animation(.spring(response: 0.3, dampingFraction: 0.6), value: current)
                    .frame(
                        width: isLast ? geometry.size.width : nil,
                        alignment: .trailing
                    )
                    .position(
                        x: isLast ? geometry.size.width / 2 : geometry.size.width * (zone.start + zone.end) / 2 - 14,
                        y: 30
                    )
                }
            }
            .frame(height: 64)
        }
        .accessibilityHidden(true)
    }
}

extension FluffLevel {
    /// The word shown for a fluff level.
    var title: LocalizedStringKey {
        switch self {
        case .soft: "Soft"
        case .cuddly: "Cuddly"
        case .firm: "Firm"
        }
    }

    /// The picture shown for a fluff level.
    var systemImage: String {
        switch self {
        case .soft: "cloud.fill"
        case .cuddly: "heart.fill"
        case .firm: "star.fill"
        }
    }
}

#Preview {
    let store = FriendStore(inMemory: true)
    let friend = store.createDraft(animalID: CatalogLoader.loadBundled().animals.first?.id ?? "")
    FluffStationView(friend: friend)
        .previewEnvironment(store: store)
}
