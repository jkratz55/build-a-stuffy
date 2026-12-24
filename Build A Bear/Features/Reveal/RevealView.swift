import SwiftUI

/// S7 — Ta-da! The finished friend with confetti and one button that puts it on the shelf.
/// (The friendship card and photo button arrive in WP-32.) See docs/SPEC.md §2.2.
struct RevealView: View {
    let friend: SavedFriend

    @Environment(AppRouter.self) private var router
    @Environment(FriendStore.self) private var store
    @Environment(\.catalog) private var catalog
    @State private var attention = 0

    var body: some View {
        VStack(spacing: 0) {
            ZStack(alignment: .topLeading) {
                PlushieStage(design: friend.design(in: catalog), nameTag: friend.name, attention: attention)
                Confetti()
                BackButton()
                    .padding(16)
            }
            BigButton(title: "Put on My Shelf", systemImage: "heart.fill", action: save)
                .accessibilityIdentifier("reveal.save")
                .padding(.vertical, 20)
                .frame(maxWidth: .infinity)
                .background(Theme.cream)
        }
        .background(Theme.cream.ignoresSafeArea())
        .onAppear { attention += 1 }
    }

    private func save() {
        store.finish(friend)
        store.refreshThumbnail(for: friend, catalog: catalog)
        store.flush()
        router.highlightedFriendID = friend.id
        // Leave the creation flow behind: Back from the shelf goes Home.
        router.replaceAll(with: [.shelf])
    }
}

#Preview {
    let store = FriendStore(inMemory: true)
    let friend = store.createDraft(animalID: CatalogLoader.loadBundled().animals.first?.id ?? "")
    RevealView(friend: friend)
        .previewEnvironment(store: store)
        .onAppear { store.rename(friend, to: "Biscuit") }
}
