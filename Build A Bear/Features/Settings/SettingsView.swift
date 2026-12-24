import SwiftUI
import SwiftData

/// S10 — Settings, for the parent. Reached by holding the gear on Home for three seconds.
/// Unlike the rest of the game this screen is meant to be read. See docs/SPEC.md §2.2.
struct SettingsView: View {
    @Environment(FriendStore.self) private var store
    @Environment(AppSettings.self) private var settings
    @Environment(SoundPlayer.self) private var sound: SoundPlayer?

    @Query private var everyone: [SavedFriend]
    @State private var isConfirmingDelete = false
    @State private var typedConfirmation = ""

    /// The word a parent must type before everything is deleted.
    static let deleteWord = "DELETE"

    var body: some View {
        @Bindable var settings = settings
        VStack(spacing: 0) {
            HStack {
                BackButton()
                Spacer()
                Text("For Grown-Ups")
                    .font(Theme.font(36))
                    .foregroundStyle(Theme.cocoa)
                Spacer()
                Color.clear.frame(width: 76, height: 76)
            }
            .padding(16)
            .background(Theme.peach)

            ScrollView {
                VStack(spacing: 18) {
                    if store.isTemporary {
                        section(icon: "exclamationmark.triangle.fill", title: "Friends can't be saved right now") {
                            Text("The app could not open its storage, so friends made now will be gone when it closes. Restarting the iPad usually fixes this.")
                        }
                    }

                    section(icon: "speaker.wave.2.fill", title: "Sound") {
                        Toggle("Sound effects", isOn: $settings.soundEnabled)
                            .tint(Theme.berry)
                            .accessibilityIdentifier("settings.sound")
                            .onChange(of: settings.soundEnabled) { _, isOn in
                                if isOn { sound?.play(.equip) }
                            }
                    }

                    section(icon: "lock.fill", title: "Keeping her in the game") {
                        Text("Guided Access keeps the iPad in this app until you unlock it. Turn it on in the Settings app under Accessibility, then triple-click the top button (or the Home button) while the game is open.")
                    }

                    section(icon: "trash.fill", title: "Start over") {
                        Text("This removes every friend on the shelf for good.")
                        Button(role: .destructive) {
                            typedConfirmation = ""
                            isConfirmingDelete = true
                        } label: {
                            Text("Delete all \(everyone.filter { !$0.isDraft }.count) friends")
                                .font(Theme.font(18))
                                .padding(.horizontal, 18)
                                .frame(minHeight: 48)
                        }
                        .buttonStyle(.borderedProminent)
                        .tint(Theme.berry)
                        .disabled(everyone.isEmpty)
                        .accessibilityIdentifier("settings.deleteAll")
                    }

                    section(icon: "heart.fill", title: "About") {
                        Text("Stuffie Studio works entirely on this iPad. It has no ads, no purchases and no accounts, and it never connects to the internet. The only thing it stores is the friends she makes.")
                        Text("All pictures and sounds were made for this game.")
                    }
                }
                .padding(24)
                .frame(maxWidth: 680)
                .frame(maxWidth: .infinity)
            }
        }
        .background(Theme.cream.ignoresSafeArea())
        .alert("Delete every friend?", isPresented: $isConfirmingDelete) {
            TextField("Type \(Self.deleteWord)", text: $typedConfirmation)
                .textInputAutocapitalization(.characters)
                .autocorrectionDisabled()
            Button("Delete", role: .destructive) {
                store.deleteAll()
            }
            .disabled(typedConfirmation.trimmingCharacters(in: .whitespaces).uppercased() != Self.deleteWord)
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("This cannot be undone. Type \(Self.deleteWord) to confirm.")
        }
    }

    private func section<Content: View>(
        icon: String,
        title: LocalizedStringKey,
        @ViewBuilder content: () -> Content
    ) -> some View {
        VStack(alignment: .leading, spacing: 10) {
            Label {
                Text(title).font(Theme.font(22))
            } icon: {
                Image(systemName: icon).font(.system(size: 20, weight: .heavy))
            }
            .foregroundStyle(Theme.cocoa)
            content()
                .font(Theme.font(17, weight: .medium))
                .foregroundStyle(Theme.cocoa.opacity(0.85))
        }
        .padding(20)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(.white, in: .rect(cornerRadius: 24))
    }
}

/// The gear on Home. It only opens after being held for three seconds, which keeps small
/// fingers out of the grown-up screen.
struct ParentGateButton: View {
    let action: () -> Void

    @State private var isHolding = false
    private let holdSeconds = 3.0

    var body: some View {
        Image(systemName: "gearshape.fill")
            .font(.system(size: 24, weight: .heavy))
            .foregroundStyle(Theme.cocoa.opacity(0.7))
            .frame(width: Theme.Metrics.minTarget, height: Theme.Metrics.minTarget)
            .background(Theme.cream.opacity(0.9), in: .circle)
            .overlay {
                // A ring that fills while the gear is held.
                Circle()
                    .trim(from: 0, to: isHolding ? 1 : 0)
                    .stroke(Theme.berry, style: StrokeStyle(lineWidth: 5, lineCap: .round))
                    .rotationEffect(.degrees(-90))
                    .animation(isHolding ? .linear(duration: holdSeconds) : .easeOut(duration: 0.2), value: isHolding)
            }
            .contentShape(.circle)
            .onLongPressGesture(minimumDuration: holdSeconds, maximumDistance: 40) {
                isHolding = false
                action()
            } onPressingChanged: { pressing in
                isHolding = pressing
            }
            .accessibilityElement()
            .accessibilityIdentifier("home.settings")
            .accessibilityLabel(Text("Settings for grown-ups"))
            .accessibilityHint(Text("Press and hold for three seconds"))
            .accessibilityAddTraits(.isButton)
            .accessibilityAction(.default, action)
    }
}

#Preview {
    SettingsView()
        .previewEnvironment()
}
