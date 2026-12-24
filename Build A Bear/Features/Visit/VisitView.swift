import SwiftUI
import SwiftData

/// S9 — Visit: one friend, large, with everything she can do to it. See docs/SPEC.md §2.2.
struct VisitView: View {
    let friend: SavedFriend

    @Environment(AppRouter.self) private var router
    @Environment(FriendStore.self) private var store
    @Environment(\.catalog) private var catalog
    @Environment(SoundPlayer.self) private var sound: SoundPlayer?
    @State private var isSayingGoodbye = false

    var body: some View {
        // After "Goodbye" the friend is gone; draw nothing while the screen slides away.
        if friend.isDeleted || friend.modelContext == nil {
            Theme.cream.ignoresSafeArea()
        } else {
            content
        }
    }

    private var content: some View {
        VStack(spacing: 0) {
            ZStack(alignment: .top) {
                PlushieStage(design: friend.design(in: catalog), nameTag: friend.name, friendName: friend.name, isPlayful: true) {
                    sound?.play(.giggle)
                }
                HStack(alignment: .top) {
                    BackButton()
                    Spacer()
                    RoundIconButton(
                        systemImage: friend.isFavorite ? "heart.fill" : "heart",
                        label: "Favorite",
                        tint: friend.isFavorite ? Theme.bubblegum : Theme.cream
                    ) {
                        store.toggleFavorite(friend)
                    }
                    .accessibilityIdentifier("visit.heart")
                    .accessibilityValue(friend.isFavorite ? Text("on") : Text("off"))
                }
                .padding(16)
            }

            // Wraps onto two rows when the window is narrow.
            ViewThatFits {
                HStack(spacing: 16) { actions }
                VStack(spacing: 12) {
                    HStack(spacing: 16) { primaryActions }
                    HStack(spacing: 16) { secondaryActions }
                }
            }
            .padding(.vertical, 18)
            .padding(.horizontal, 16)
            .frame(maxWidth: .infinity)
            .background(Theme.cream)
        }
        .background(Theme.cream.ignoresSafeArea())
        .overlay {
            if isSayingGoodbye {
                goodbyeConfirmation
            }
        }
        .animation(.easeOut(duration: 0.2), value: isSayingGoodbye)
    }

    @ViewBuilder private var actions: some View {
        primaryActions
        secondaryActions
    }

    @ViewBuilder private var primaryActions: some View {
        BigButton(title: "Change Outfit", systemImage: "tshirt.fill") {
            router.show(.dressing(friend.id))
        }
        .accessibilityIdentifier("visit.changeOutfit")
    }

    @ViewBuilder private var secondaryActions: some View {
        RoundIconButton(systemImage: "plus.square.on.square", label: "Make a Twin", tint: Theme.sunshine) {
            let twin = store.duplicate(friend)
            // Open the copy in the Dressing Room; Back leads to the twin, then the shelf.
            router.replaceAll(with: [.shelf, .visit(twin.id), .dressing(twin.id)])
        }
        .accessibilityIdentifier("visit.twin")

        RoundIconButton(systemImage: "pencil", label: "Rename", tint: Theme.sky) {
            router.show(.naming(friend.id))
        }
        .accessibilityIdentifier("visit.rename")

        TakePictureButton(friend: friend, isCompact: true)
            .accessibilityIdentifier("visit.picture")

        RoundIconButton(systemImage: "hand.wave.fill", label: "Say Goodbye", tint: Theme.peach) {
            isSayingGoodbye = true
        }
        .accessibilityIdentifier("visit.goodbye")
    }

    /// Deleting is the one thing that cannot be undone, so it is deliberately slow: "Keep" is
    /// the big easy choice and "Goodbye" must be held for two seconds.
    private var goodbyeConfirmation: some View {
        ZStack {
            Theme.cocoa.opacity(0.45)
                .ignoresSafeArea()
                .onTapGesture { isSayingGoodbye = false }

            VStack(spacing: 22) {
                Image(systemName: "hand.wave.fill")
                    .font(.system(size: 64, weight: .heavy))
                    .foregroundStyle(Theme.berry)
                    .accessibilityHidden(true)
                Text("Say goodbye to \(friend.name)?")
                    .themeFont(30)
                    .foregroundStyle(Theme.cocoa)
                    .multilineTextAlignment(.center)
                BigButton(title: "Keep", systemImage: "heart.fill", tint: Theme.mint) {
                    isSayingGoodbye = false
                }
                .accessibilityIdentifier("visit.goodbye.keep")
                HoldToConfirmButton(title: "Goodbye", systemImage: "hand.wave.fill", action: sayGoodbye)
                    .accessibilityIdentifier("visit.goodbye.confirm")
            }
            .padding(34)
            .frame(maxWidth: 460)
            .background(Theme.cream, in: .rect(cornerRadius: 44))
            .overlay(RoundedRectangle(cornerRadius: 44).strokeBorder(.white, lineWidth: 6))
            .padding(24)
        }
        .transition(.opacity)
        .accessibilityAddTraits(.isModal)
    }

    private func sayGoodbye() {
        isSayingGoodbye = false
        // Leave first, then delete, so no screen is left showing a friend that is gone.
        router.replaceAll(with: [.shelf])
        store.delete(friend)
    }
}

#Preview {
    let store = FriendStore(inMemory: true)
    let friend = store.createDraft(animalID: CatalogLoader.loadBundled().animals.first?.id ?? "")
    VisitView(friend: friend)
        .previewEnvironment(store: store)
        .onAppear {
            store.rename(friend, to: "Biscuit")
            store.finish(friend)
        }
}
