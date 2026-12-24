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

    init() {
        // UI tests start from an empty, throw-away store.
        let store = FriendStore(inMemory: ProcessInfo.processInfo.arguments.contains("-uiTesting"))
        store.purgeStaleDrafts()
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
                .modelContainer(store.container)
                .preferredColorScheme(.light)
        }
        .onChange(of: scenePhase) { _, phase in
            // Nothing she made may be lost if the app is closed (docs/SPEC.md §5.1).
            if phase != .active { store.flush() }
        }
    }
}
