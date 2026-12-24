import SwiftUI
import SwiftData

/// S8 — My Friends: every finished friend on wooden shelves, newest first, with hearts for
/// favourites. See docs/SPEC.md §2.2.
struct ShelfView: View {
    @Environment(AppRouter.self) private var router
    @Environment(FriendStore.self) private var store
    @Environment(SoundPlayer.self) private var sound: SoundPlayer?

    @Query(filter: #Predicate<SavedFriend> { !$0.isDraft }, sort: \SavedFriend.createdAt, order: .reverse)
    private var friends: [SavedFriend]

    @State private var heartsOnly = false

    private var shown: [SavedFriend] {
        heartsOnly ? friends.filter(\.isFavorite) : friends
    }

    var body: some View {
        VStack(spacing: 0) {
            header
            if friends.isEmpty {
                emptyShelf
            } else {
                GeometryReader { geometry in
                    // Friends are laid out in rows so each row can stand on one long shelf board.
                    let columns = max(1, Int(geometry.size.width / 210))
                    let rows = stride(from: 0, to: shown.count, by: columns).map {
                        Array(shown[$0..<min($0 + columns, shown.count)])
                    }
                    ScrollView {
                        LazyVStack(spacing: 22) {
                            ForEach(Array(rows.enumerated()), id: \.offset) { rowIndex, row in
                                VStack(spacing: 0) {
                                    HStack(alignment: .bottom, spacing: 0) {
                                        ForEach(Array(row.enumerated()), id: \.element.id) { column, friend in
                                            FriendCard(
                                                friend: friend,
                                                index: rowIndex * columns + column,
                                                isHighlighted: router.highlightedFriendID == friend.id,
                                                open: {
                                                    sound?.play(.tap)
                                                    router.show(.visit(friend.id))
                                                },
                                                toggleHeart: {
                                                    sound?.play(friend.isFavorite ? .unequip : .equip)
                                                    store.toggleFavorite(friend)
                                                }
                                            )
                                            .frame(maxWidth: .infinity)
                                        }
                                        // Empty seats keep a short row's cards in their columns.
                                        ForEach(row.count..<columns, id: \.self) { _ in
                                            Color.clear.frame(maxWidth: .infinity, maxHeight: 1)
                                        }
                                    }
                                    ShelfPlank()
                                }
                            }
                        }
                        .padding(.vertical, 20)
                        .animation(.spring(response: 0.4, dampingFraction: 0.8), value: shown.map(\.id))
                    }
                }
            }
        }
        .background(Theme.cream.ignoresSafeArea())
        .task {
            // Let the new arrival bounce once, then forget it.
            guard router.highlightedFriendID != nil else { return }
            try? await Task.sleep(for: .seconds(2))
            router.highlightedFriendID = nil
        }
    }

    private var header: some View {
        HStack {
            BackButton()
            Spacer()
            Text("My Friends")
                .font(Theme.font(40))
                .foregroundStyle(Theme.cocoa)
                .lineLimit(1)
                .minimumScaleFactor(0.6)
            Spacer()
            RoundIconButton(
                systemImage: heartsOnly ? "heart.fill" : "heart",
                label: "Favorites only",
                tint: heartsOnly ? Theme.bubblegum : Theme.cream
            ) {
                heartsOnly.toggle()
            }
            .accessibilityIdentifier("shelf.heartsOnly")
            .accessibilityAddTraits(heartsOnly ? .isSelected : [])
            .opacity(friends.isEmpty ? 0 : 1)
            .disabled(friends.isEmpty)
        }
        .padding(16)
        .background(Theme.peach)
    }

    private var emptyShelf: some View {
        VStack(spacing: 22) {
            Spacer()
            Image(systemName: "teddybear")
                .font(.system(size: 150, weight: .light))
                .foregroundStyle(Theme.woodDark.opacity(0.7))
                .accessibilityHidden(true)
            ShelfPlank()
                .frame(maxWidth: 420)
                .clipShape(.rect(cornerRadius: 6))
            Image(systemName: "arrow.down")
                .font(.system(size: 44, weight: .heavy))
                .foregroundStyle(Theme.berry)
                .accessibilityHidden(true)
            BigButton(title: "Make a Friend", systemImage: "plus") {
                router.replaceAll(with: [.chooser])
            }
            .accessibilityIdentifier("shelf.make")
            Spacer()
        }
        .padding(24)
        .frame(maxWidth: .infinity)
    }
}

/// One friend on the shelf: its picture, a heart and its name tag.
private struct FriendCard: View {
    let friend: SavedFriend
    let index: Int
    let isHighlighted: Bool
    let open: () -> Void
    let toggleHeart: () -> Void

    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    var body: some View {
        VStack(spacing: 0) {
            Button(action: open) {
                VStack(spacing: 8) {
                    FriendThumbnail(friend: friend)
                        .frame(width: 168, height: 224)
                        .clipShape(.rect(cornerRadius: 24))
                        .overlay(RoundedRectangle(cornerRadius: 24).strokeBorder(.white, lineWidth: 5))
                        .shadow(color: Theme.cocoa.opacity(0.18), radius: 5, y: 3)
                    NameTag(name: friend.name, size: 20)
                        .frame(maxWidth: 180)
                }
                .padding(.bottom, 8)
            }
            .buttonStyle(SquishButtonStyle())
            .accessibilityIdentifier("shelf.friend.\(index)")
            .accessibilityLabel(friend.name)
            .overlay(alignment: .topTrailing) {
                Button(action: toggleHeart) {
                    Image(systemName: friend.isFavorite ? "heart.fill" : "heart")
                        .font(.system(size: 28, weight: .heavy))
                        .foregroundStyle(friend.isFavorite ? Theme.berry : Theme.cocoa.opacity(0.55))
                        .frame(width: Theme.Metrics.minTarget, height: Theme.Metrics.minTarget)
                        .background(Theme.cream, in: .circle)
                        .overlay(Circle().strokeBorder(.white, lineWidth: 4))
                        .shadow(color: Theme.cocoa.opacity(0.2), radius: 3, y: 2)
                }
                .buttonStyle(SquishButtonStyle())
                .offset(x: 22, y: -14)
                .accessibilityIdentifier("shelf.heart.\(index)")
                .accessibilityLabel(Text("Favorite"))
                .accessibilityValue(friend.isFavorite ? Text("on") : Text("off"))
            }
            .phaseAnimator([0.0, -26.0, 0.0, -12.0, 0.0], trigger: isHighlighted) { view, lift in
                view.offset(y: isHighlighted && !reduceMotion ? lift : 0)
            } animation: { _ in
                .spring(response: 0.28, dampingFraction: 0.55)
            }
        }
    }
}

#Preview("Empty") {
    ShelfView()
        .previewEnvironment()
}

#Preview("With friends") {
    let store = FriendStore(inMemory: true)
    let catalog = CatalogLoader.loadBundled()
    ShelfView()
        .previewEnvironment(store: store)
        .onAppear {
            for name in ["Biscuit", "Maple", "Pudding"] {
                let friend = store.createDraft(animalID: catalog.animals.first?.id ?? "")
                store.rename(friend, to: name)
                store.finish(friend)
            }
        }
}
