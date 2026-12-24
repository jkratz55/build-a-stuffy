import Foundation
import Observation

/// One sitting in the Dressing Room with one friend: the current look, the undo history,
/// and write-through saving. Views call these methods; they never change a `SavedFriend`
/// themselves. See docs/SPEC.md §6.7.
@Observable
final class WorkshopSession {
    static let maxUndo = 20

    let friend: SavedFriend
    private(set) var design: PlushieDesign
    private(set) var undoStack: [PlushieDesign] = []

    @ObservationIgnored private let store: FriendStore
    @ObservationIgnored private let catalog: Catalog
    @ObservationIgnored private var generator = SystemRandomNumberGenerator()
    /// True when the look has changed since the shelf picture was last rendered.
    @ObservationIgnored private var thumbnailIsStale: Bool

    init(friend: SavedFriend, store: FriendStore, catalog: Catalog) {
        self.friend = friend
        self.store = store
        self.catalog = catalog
        self.design = friend.design(in: catalog)
        self.thumbnailIsStale = friend.thumbnailPNG == nil
    }

    var canUndo: Bool { !undoStack.isEmpty }
    var isWearingAnything: Bool { !design.equipped.isEmpty }

    func isWearing(_ item: WardrobeItem) -> Bool {
        design.isWearing(item)
    }

    /// True when every piece of the outfit is on.
    func isWearing(_ outfit: Outfit) -> Bool {
        let pieces = catalog.items(of: outfit)
        return !pieces.isEmpty && pieces.allSatisfy(design.isWearing)
    }

    // MARK: Changes — each one is a single undo step

    func toggle(_ item: WardrobeItem) {
        commit(Wardrobe.toggle(item, in: design, catalog: catalog))
    }

    /// Puts the outfit on, or takes all of it off if it is already fully on.
    func toggle(_ outfit: Outfit) {
        if isWearing(outfit) {
            commit(catalog.items(of: outfit).reduce(design) { Wardrobe.takeOff($1.slot, in: $0) })
        } else {
            commit(Wardrobe.apply(outfit, to: design, catalog: catalog))
        }
    }

    func setPlace(_ place: Place) {
        var changed = design
        changed.placeID = place.id
        commit(changed)
    }

    func clear() {
        commit(Wardrobe.clear(design))
    }

    func surprise() {
        commit(Wardrobe.surprise(for: design, catalog: catalog, using: &generator))
    }

    func undo() {
        guard let previous = undoStack.popLast() else { return }
        design = previous
        save()
    }

    /// Call when leaving the Dressing Room: refreshes the shelf picture and writes to disk.
    func finishEditing() {
        if thumbnailIsStale {
            store.refreshThumbnail(for: friend, catalog: catalog)
            thumbnailIsStale = false
        }
        store.flush()
    }

    private func commit(_ newDesign: PlushieDesign) {
        guard newDesign != design else { return }
        undoStack.append(design)
        if undoStack.count > Self.maxUndo {
            undoStack.removeFirst(undoStack.count - Self.maxUndo)
        }
        design = newDesign
        save()
    }

    private func save() {
        store.update(friend, design: design)
        thumbnailIsStale = true
    }
}
