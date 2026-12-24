import SwiftUI

/// S6 — Name Your Friend. A pre-reader can finish this screen with only the dice and Done:
/// the dice picks a name, and Done with an empty box picks one too. See docs/SPEC.md §2.2.
struct NamingView: View {
    let friend: SavedFriend

    @Environment(AppRouter.self) private var router
    @Environment(FriendStore.self) private var store
    @Environment(\.catalog) private var catalog
    @Environment(SoundPlayer.self) private var sound: SoundPlayer?
    @State private var name: String
    @FocusState private var isTyping: Bool

    init(friend: SavedFriend) {
        self.friend = friend
        _name = State(initialValue: friend.name)
    }

    var body: some View {
        AdaptiveSplit(primaryFraction: 0.58) { _ in
            ZStack(alignment: .top) {
                PlushieStage(design: friend.design(in: catalog), nameTag: FriendStore.cleanName(name), friendName: FriendStore.cleanName(name)) {
                    sound?.play(.giggle)
                }
                    .animation(.spring(response: 0.3, dampingFraction: 0.7), value: name.isEmpty)
                HStack(alignment: .top) {
                    BackButton()
                    Spacer()
                    if friend.isDraft {
                        StepStones(current: .name)
                    }
                    Spacer()
                    Color.clear.frame(width: 76, height: 76)
                }
                .padding(16)
            }
        } secondary: { _ in
            form
        }
        .background(Theme.cream.ignoresSafeArea())
    }

    private var form: some View {
        VStack(spacing: 22) {
            Spacer(minLength: 0)
            Text("What's my name?")
                .themeFont(34)
                .foregroundStyle(Theme.cocoa)
                .multilineTextAlignment(.center)

            HStack(spacing: 14) {
                TextField("Name", text: $name)
                    .themeFont(32)
                    .foregroundStyle(Theme.cocoa)
                    .multilineTextAlignment(.center)
                    .textInputAutocapitalization(.words)
                    .autocorrectionDisabled()
                    .submitLabel(.done)
                    .focused($isTyping)
                    .onSubmit { isTyping = false }
                    .padding(.horizontal, 22)
                    .frame(minHeight: 76)
                    .background(.white, in: .capsule)
                    .overlay(Capsule().strokeBorder(Theme.woodDark, lineWidth: 4))
                    .accessibilityIdentifier("naming.field")
                    .onChange(of: name) { _, typed in
                        if typed.count > FriendStore.maxNameLength {
                            name = String(typed.prefix(FriendStore.maxNameLength))
                        }
                    }

                RoundIconButton(systemImage: "dice.fill", label: "Pick a name for me", tint: Theme.sunshine) {
                    name = randomName()
                }
                .accessibilityIdentifier("naming.dice")
            }
            .frame(maxWidth: 460)

            BigButton(title: "Done", systemImage: "checkmark", tint: Theme.mint, action: done)
                .accessibilityIdentifier("naming.done")
            Spacer(minLength: 0)
        }
        .padding(24)
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(Theme.cream)
    }

    /// A name from the bundled list that is different from the one showing.
    private func randomName() -> String {
        catalog.names.filter { $0 != name }.randomElement() ?? "Biscuit"
    }

    private func done() {
        isTyping = false
        let cleaned = FriendStore.cleanName(name)
        store.rename(friend, to: cleaned.isEmpty ? randomName() : cleaned)
        if friend.isDraft {
            router.show(.reveal(friend.id))
        } else {
            router.back()
        }
    }
}

#Preview {
    let store = FriendStore(inMemory: true)
    let friend = store.createDraft(animalID: CatalogLoader.loadBundled().animals.first?.id ?? "")
    NamingView(friend: friend)
        .previewEnvironment(store: store)
}
