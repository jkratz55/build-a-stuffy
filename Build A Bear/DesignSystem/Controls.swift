import SwiftUI

/// Every button gently squishes when pressed, so a tap always shows feedback at once.
struct SquishButtonStyle: ButtonStyle {
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(configuration.isPressed ? 0.93 : 1)
            .animation(.spring(response: 0.25, dampingFraction: 0.6), value: configuration.isPressed)
    }
}

/// The main action on a screen: a wide pill with a picture and a word.
struct BigButton: View {
    let title: LocalizedStringKey
    let systemImage: String
    var tint: Color = Theme.bubblegum
    let action: () -> Void

    @Environment(SoundPlayer.self) private var sound: SoundPlayer?

    var body: some View {
        Button {
            sound?.play(.tap)
            action()
        } label: {
            HStack(spacing: 14) {
                Image(systemName: systemImage)
                    .font(.system(size: 32, weight: .heavy))
                    // Decoration: a tick symbol must not make the button read as "selected".
                    .accessibilityHidden(true)
                Text(title)
                    .themeFont(30)
                    .lineLimit(1)
                    .minimumScaleFactor(0.6)
            }
            .foregroundStyle(Theme.cocoa)
            .padding(.horizontal, 34)
            .frame(minHeight: Theme.Metrics.primaryHeight)
            .background(tint, in: .capsule)
            .overlay(Capsule().strokeBorder(.white, lineWidth: 5))
            .shadow(color: Theme.cocoa.opacity(0.22), radius: 6, y: 4)
        }
        .buttonStyle(SquishButtonStyle())
    }
}

/// A round picture-only button. Always give it a spoken label.
struct RoundIconButton: View {
    let systemImage: String
    let label: LocalizedStringKey
    var tint: Color = Theme.cream
    var size: CGFloat = 76
    let action: () -> Void

    @Environment(\.isEnabled) private var isEnabled
    @Environment(SoundPlayer.self) private var sound: SoundPlayer?

    var body: some View {
        Button {
            sound?.play(.tap)
            action()
        } label: {
            Image(systemName: systemImage)
                .font(.system(size: size * 0.42, weight: .heavy))
                .accessibilityHidden(true)
                .foregroundStyle(Theme.cocoa)
                .frame(width: size, height: size)
                .background(tint, in: .circle)
                .overlay(Circle().strokeBorder(.white, lineWidth: 5))
                .shadow(color: Theme.cocoa.opacity(0.22), radius: 5, y: 3)
                .opacity(isEnabled ? 1 : 0.45)
        }
        .buttonStyle(SquishButtonStyle())
        .accessibilityLabel(label)
    }
}

/// The big back arrow that is on every screen except Home.
struct BackButton: View {
    @Environment(AppRouter.self) private var router

    var body: some View {
        RoundIconButton(systemImage: "arrow.backward", label: "Back") {
            router.back()
        }
        .accessibilityIdentifier("nav.back")
    }
}

/// A friend's name on a little tag.
struct NameTag: View {
    let name: String
    var size: CGFloat = 30

    var body: some View {
        Text(name)
            .themeFont(size)
            .foregroundStyle(Theme.cocoa)
            .lineLimit(1)
            .minimumScaleFactor(0.5)
            .padding(.horizontal, size * 0.8)
            .padding(.vertical, size * 0.3)
            .background(Theme.cream, in: .capsule)
            .overlay(Capsule().strokeBorder(Theme.woodDark, lineWidth: 3))
            .shadow(color: Theme.cocoa.opacity(0.18), radius: 3, y: 2)
    }
}

/// The row of picture "stepping stones" that shows where she is while making a friend.
struct StepStones: View {
    enum Step: Int, CaseIterable {
        case pick, fluff, wish, dress, name

        var systemImage: String {
            switch self {
            case .pick: "hand.point.up.left.fill"
            case .fluff: "cloud.fill"
            case .wish: "star.fill"
            case .dress: "tshirt.fill"
            case .name: "tag.fill"
            }
        }

        var label: LocalizedStringKey {
            switch self {
            case .pick: "Pick"
            case .fluff: "Fluff"
            case .wish: "Wish"
            case .dress: "Dress"
            case .name: "Name"
            }
        }
    }

    let current: Step

    var body: some View {
        HStack(spacing: 8) {
            ForEach(Step.allCases, id: \.self) { step in
                let isCurrent = step == current
                let isDone = step.rawValue < current.rawValue
                Image(systemName: isDone ? "checkmark" : step.systemImage)
                    .font(.system(size: isCurrent ? 22 : 15, weight: .heavy))
                    .foregroundStyle(Theme.cocoa.opacity(isCurrent || isDone ? 1 : 0.45))
                    .frame(width: isCurrent ? 54 : 36, height: isCurrent ? 54 : 36)
                    .background(isCurrent ? Theme.sunshine : (isDone ? Theme.mint : Theme.cream), in: .circle)
                    .overlay(Circle().strokeBorder(.white, lineWidth: 4))
            }
        }
        .padding(8)
        .background(Theme.cream.opacity(0.85), in: .capsule)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(Text("Step \(current.rawValue + 1) of \(Step.allCases.count)"))
        .accessibilityValue(Text(current.label))
    }
}

/// A wooden shelf board, drawn under things that sit on a shelf. Boards placed side by
/// side with no gap join into one long shelf.
struct ShelfPlank: View {
    var body: some View {
        VStack(spacing: 0) {
            Theme.woodLight.frame(height: 10)
            Theme.woodDark.frame(height: 16)
        }
        .accessibilityHidden(true)
    }
}

/// Two areas that sit side by side when the container is wide and stack when it is tall.
/// Layout follows the container's shape, never the device orientation (docs/SPEC.md §5.4).
struct AdaptiveSplit<Primary: View, Secondary: View>: View {
    /// Share of the long side given to the primary area.
    var primaryFraction: CGFloat = 0.55
    /// Receives true when the areas are side by side.
    @ViewBuilder let primary: (Bool) -> Primary
    @ViewBuilder let secondary: (Bool) -> Secondary

    var body: some View {
        GeometryReader { geometry in
            let isWide = geometry.size.width > geometry.size.height
            // AnyLayout keeps the children's identity (and state) when the shape flips.
            let layout = isWide ? AnyLayout(HStackLayout(spacing: 0)) : AnyLayout(VStackLayout(spacing: 0))
            layout {
                primary(isWide)
                    .frame(
                        width: isWide ? geometry.size.width * primaryFraction : geometry.size.width,
                        height: isWide ? geometry.size.height : geometry.size.height * primaryFraction
                    )
                    .clipped()
                secondary(isWide)
                    .frame(maxWidth: .infinity, maxHeight: .infinity)
            }
        }
    }
}

/// A button that only fires after being held down, for the one destructive action.
struct HoldToConfirmButton: View {
    let title: LocalizedStringKey
    let systemImage: String
    var duration: Double = 2
    let action: () -> Void

    @State private var isHolding = false

    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: systemImage)
                .font(.system(size: 26, weight: .heavy))
            Text(title)
                .themeFont(24)
        }
        .foregroundStyle(Theme.cocoa)
        .padding(.horizontal, 28)
        .frame(minHeight: Theme.Metrics.minTarget + 8)
        .background(alignment: .leading) {
            GeometryReader { geometry in
                ZStack(alignment: .leading) {
                    Theme.peach
                    Theme.berry.opacity(0.55)
                        .frame(width: isHolding ? geometry.size.width : 0)
                        .animation(isHolding ? .linear(duration: duration) : .easeOut(duration: 0.2), value: isHolding)
                }
            }
        }
        .clipShape(.capsule)
        .overlay(Capsule().strokeBorder(.white, lineWidth: 5))
        .contentShape(.capsule)
        .onLongPressGesture(minimumDuration: duration, maximumDistance: 60) {
            isHolding = false
            action()
        } onPressingChanged: { pressing in
            isHolding = pressing
        }
        .accessibilityElement(children: .combine)
        .accessibilityAddTraits(.isButton)
        .accessibilityHint(Text("Press and hold"))
        .accessibilityAction { action() }
    }
}

#Preview {
    VStack(spacing: 24) {
        StepStones(current: .dress)
        BigButton(title: "Pick Me!", systemImage: "heart.fill") {}
        HStack {
            RoundIconButton(systemImage: "arrow.uturn.backward", label: "Undo") {}
            RoundIconButton(systemImage: "dice.fill", label: "Surprise me", tint: Theme.bubblegum) {}
        }
        NameTag(name: "Biscuit")
        HoldToConfirmButton(title: "Goodbye", systemImage: "hand.wave.fill") {}
        ShelfPlank().frame(width: 240)
    }
    .padding(40)
    .background(Theme.sky)
}
