#if DEBUG
import Foundation

/// Fills the shelf with made-up friends for trying the game with a lot of content.
/// Launch a DEBUG build with `-seedFriends 100` to top the shelf up to 100 friends.
enum DebugSeeder {
    static func seedIfRequested(store: FriendStore, catalog: Catalog) {
        let arguments = ProcessInfo.processInfo.arguments
        guard let flag = arguments.firstIndex(of: "-seedFriends"),
              arguments.indices.contains(flag + 1),
              let target = Int(arguments[flag + 1]),
              !catalog.animals.isEmpty else { return }

        var generator = SeededGenerator(seed: 20261224)
        let missing = target - store.savedFriends().count
        guard missing > 0 else { return }
        for index in 0..<missing {
            let animal = catalog.animals[index % catalog.animals.count]
            let friend = store.createDraft(animalID: animal.id)
            let design = Wardrobe.surprise(for: PlushieDesign(animalID: animal.id), catalog: catalog, using: &generator)
            store.update(friend, design: design)
            store.rename(friend, to: catalog.names.randomElement(using: &generator) ?? "Friend \(index + 1)")
            store.finish(friend)
            if index % 3 == 0 { store.toggleFavorite(friend) }
            store.refreshThumbnail(for: friend, catalog: catalog)
        }
        store.flush()
    }
}
#endif
