import SwiftUI
import SwiftData

@main
struct StuffieStudioApp: App {
    /// Loaded once at launch; it is small and synchronous.
    private let catalog = CatalogLoader.loadBundled()
    @State private var store: FriendStore
    @State private var router = AppRouter()
    @State private var settings: AppSettings
    @State private var sound: SoundPlayer
    @Environment(\.scenePhase) private var scenePhase

    private let isUITesting: Bool

    init() {
        let arguments = ProcessInfo.processInfo.arguments
        isUITesting = arguments.contains("-uiTesting")

        let store: FriendStore
        if isUITesting {
            // UI tests use their own store file so they never touch real friends. Passing
            // `-resetStore` as well starts it empty; leaving it out keeps what the last
            // launch saved, which lets a test check that friends survive a relaunch.
            let folder = FileManager.default.temporaryDirectory.appendingPathComponent("ui-testing-store")
            if arguments.contains("-resetStore") {
                try? FileManager.default.removeItem(at: folder)
            }
            store = FriendStore(storage: .file(folder.appendingPathComponent("friends.store")))
        } else {
            store = FriendStore()
        }
        store.purgeStaleDrafts()
        #if DEBUG
        DebugSeeder.seedIfRequested(store: store, catalog: catalog)
        #endif
        _store = State(initialValue: store)
        let settings = AppSettings()
        _settings = State(initialValue: settings)
        _sound = State(initialValue: SoundPlayer(settings: settings))
    }

    var body: some Scene {
        WindowGroup {
            RootView()
                .environment(\.catalog, catalog)
                .environment(store)
                .environment(router)
                .environment(settings)
                .environment(sound)
                .environment(\.isUITesting, isUITesting)
                .modelContainer(store.container)
                .preferredColorScheme(.light)
        }
        .onChange(of: scenePhase) { _, phase in
            // Nothing she made may be lost if the app is closed (docs/SPEC.md §5.1).
            if phase != .active { store.flush() }
        }
    }
}
