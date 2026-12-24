import Foundation
import SwiftData
import os

/// The only type that writes friends to storage. Views read lists with `@Query` and make
/// every change through here. See docs/SPEC.md §6.6.
@Observable
final class FriendStore {
    static let maxNameLength = 20

    let container: ModelContainer
    /// True when the on-disk store could not be opened, so friends made in this session
    /// will not survive a relaunch. Shown to the parent in Settings.
    let isTemporary: Bool

    @ObservationIgnored private var pendingSave: Task<Void, Never>?
    @ObservationIgnored private let logger = Logger(subsystem: "StuffieStudio", category: "FriendStore")
    private var context: ModelContext { container.mainContext }

    /// Where friends are kept.
    enum Storage {
        /// The app's normal store.
        case standard
        /// Nothing on disk; for unit tests and previews.
        case inMemory
        /// A store at a specific file, so UI tests can relaunch the app and find their data.
        case file(URL)
    }

    /// - Parameter inMemory: keep nothing on disk; for tests and previews.
    convenience init(inMemory: Bool = false) {
        self.init(storage: inMemory ? .inMemory : .standard)
    }

    init(storage: Storage) {
        let schema = Schema([SavedFriend.self])
        let inMemory: Bool
        let configuration: ModelConfiguration?
        switch storage {
        case .standard:
            inMemory = false
            configuration = ModelConfiguration(schema: schema)
        case .inMemory:
            inMemory = true
            configuration = nil
        case .file(let url):
            inMemory = false
            try? FileManager.default.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
            configuration = ModelConfiguration(schema: schema, url: url)
        }
        if let configuration, let onDisk = try? ModelContainer(for: schema, configurations: configuration) {
            container = onDisk
            isTemporary = false
            return
        }
        do {
            container = try ModelContainer(
                for: schema,
                configurations: ModelConfiguration(schema: schema, isStoredInMemoryOnly: true)
            )
        } catch {
            // An in-memory store has nothing on disk that could be damaged, so this cannot
            // happen in practice; there is no further fallback to offer.
            fatalError("Could not create even an in-memory store: \(error)")
        }
        isTemporary = !inMemory
        if isTemporary {
            logger.error("Could not open the friend store on disk; using a temporary one")
        }
    }

    // MARK: Reading

    func friend(id: UUID) -> SavedFriend? {
        var descriptor = FetchDescriptor<SavedFriend>(predicate: #Predicate { $0.id == id })
        descriptor.fetchLimit = 1
        return (try? context.fetch(descriptor))?.first
    }

    /// The unfinished friend, if there is one.
    func currentDraft() -> SavedFriend? {
        var descriptor = FetchDescriptor<SavedFriend>(
            predicate: #Predicate { $0.isDraft },
            sortBy: [SortDescriptor(\.updatedAt, order: .reverse)]
        )
        descriptor.fetchLimit = 1
        return (try? context.fetch(descriptor))?.first
    }

    /// Finished friends, newest first.
    func savedFriends() -> [SavedFriend] {
        let descriptor = FetchDescriptor<SavedFriend>(
            predicate: #Predicate { !$0.isDraft },
            sortBy: [SortDescriptor(\.createdAt, order: .reverse)]
        )
        return (try? context.fetch(descriptor)) ?? []
    }

    // MARK: Making a friend

    /// Starts a new friend. There is only ever one draft, so any earlier one is discarded.
    @discardableResult
    func createDraft(animalID: String, now: Date = .now) -> SavedFriend {
        deleteDrafts()
        let friend = SavedFriend(design: PlushieDesign(animalID: animalID), isDraft: true, now: now)
        context.insert(friend)
        saveNow()
        return friend
    }

    /// Turns a draft into a finished friend. Its "Made on" date is the moment it is finished.
    func finish(_ friend: SavedFriend, now: Date = .now) {
        guard friend.isDraft else { return }
        friend.isDraft = false
        friend.createdAt = now
        friend.updatedAt = now
        saveNow()
    }

    /// A finished copy of a friend that can be changed without affecting the original.
    @discardableResult
    func duplicate(_ friend: SavedFriend, now: Date = .now) -> SavedFriend {
        let twin = SavedFriend(
            name: friend.name,
            design: friend.design ?? PlushieDesign(animalID: ""),
            isDraft: false,
            now: now
        )
        twin.thumbnailPNG = friend.thumbnailPNG
        context.insert(twin)
        saveNow()
        return twin
    }

    // MARK: Changing a friend

    /// Stores a new look. Saving to disk is debounced so rapid taps cost one write.
    func update(_ friend: SavedFriend, design: PlushieDesign, now: Date = .now) {
        friend.setDesign(design, now: now)
        scheduleSave()
    }

    func rename(_ friend: SavedFriend, to name: String, now: Date = .now) {
        friend.name = Self.cleanName(name)
        friend.updatedAt = now
        saveNow()
    }

    func toggleFavorite(_ friend: SavedFriend) {
        friend.isFavorite.toggle()
        saveNow()
    }

    func setThumbnail(_ png: Data?, for friend: SavedFriend) {
        friend.thumbnailPNG = png
        scheduleSave()
    }

    // MARK: Removing

    func delete(_ friend: SavedFriend) {
        context.delete(friend)
        saveNow()
    }

    func deleteAll() {
        try? context.delete(model: SavedFriend.self)
        saveNow()
    }

    /// Removes a draft nobody has touched for a long time. Call once at launch.
    func purgeStaleDrafts(olderThanDays days: Int = 30, now: Date = .now) {
        guard let cutoff = Calendar.current.date(byAdding: .day, value: -days, to: now) else { return }
        let descriptor = FetchDescriptor<SavedFriend>(predicate: #Predicate { $0.isDraft && $0.updatedAt < cutoff })
        for stale in (try? context.fetch(descriptor)) ?? [] {
            context.delete(stale)
        }
        saveNow()
    }

    // MARK: Saving

    /// Writes any pending changes immediately. Call when the app is about to go inactive.
    func flush() {
        saveNow()
    }

    /// Trims a typed name and limits its length. May return an empty string.
    static func cleanName(_ raw: String) -> String {
        String(raw.trimmingCharacters(in: .whitespacesAndNewlines).prefix(maxNameLength))
            .trimmingCharacters(in: .whitespacesAndNewlines)
    }

    private func deleteDrafts() {
        let descriptor = FetchDescriptor<SavedFriend>(predicate: #Predicate { $0.isDraft })
        for draft in (try? context.fetch(descriptor)) ?? [] {
            context.delete(draft)
        }
    }

    private func scheduleSave() {
        pendingSave?.cancel()
        pendingSave = Task { [weak self] in
            try? await Task.sleep(for: .milliseconds(500))
            guard !Task.isCancelled else { return }
            self?.saveNow()
        }
    }

    private func saveNow() {
        pendingSave?.cancel()
        pendingSave = nil
        guard context.hasChanges else { return }
        do {
            try context.save()
        } catch {
            logger.error("Could not save friends: \(error.localizedDescription, privacy: .public)")
        }
    }
}
