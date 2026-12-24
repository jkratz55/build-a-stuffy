import SwiftData
import SwiftUI

/// The navigation shell: Home at the bottom of one stack, every other screen pushed on
/// top. The system navigation bar is hidden; screens draw their own big back button.
struct RootView: View {
    @Environment(AppRouter.self) private var router
    @Environment(FriendStore.self) private var store
    @Environment(\.catalog) private var catalog
    @Environment(\.accessibilityReduceMotion) private var systemReduceMotion
    @Environment(\.isUITesting) private var isUITesting

    var body: some View {
        @Bindable var router = router
        NavigationStack(path: $router.path) {
            HomeView()
                .toolbar(.hidden, for: .navigationBar)
                .navigationDestination(for: Route.self) { route in
                    destination(for: route)
                        .toolbar(.hidden, for: .navigationBar)
                }
        }
        .environment(\.motionReduced, systemReduceMotion || isUITesting)
        .dynamicTypeSize(...Theme.largestTextSize)
    }

    @ViewBuilder
    private func destination(for route: Route) -> some View {
        switch route {
        case .chooser:
            ChooserView()
        case .fluff(let id):
            withFriend(id) { FluffStationView(friend: $0) }
        case .charm(let id):
            withFriend(id) { WishCharmView(friend: $0) }
        case .dressing(let id):
            withFriend(id) { DressingRoomView(friend: $0, store: store, catalog: catalog) }
        case .naming(let id):
            withFriend(id) { NamingView(friend: $0) }
        case .reveal(let id):
            withFriend(id) { RevealView(friend: $0) }
        case .shelf:
            ShelfView()
        case .visit(let id):
            withFriend(id) { VisitView(friend: $0) }
        case .settings:
            SettingsView()
        }
    }

    /// Looks a friend up for a screen. If it no longer exists, quietly go Home.
    @ViewBuilder
    private func withFriend(_ id: UUID, @ViewBuilder content: (SavedFriend) -> some View) -> some View {
        if let friend = store.friend(id: id) {
            content(friend)
        } else {
            Theme.cream
                .ignoresSafeArea()
                .onAppear { router.home() }
        }
    }
}

#if DEBUG
/// Debug-only screens that can be opened directly with a launch argument.
enum DebugScreen: String, Identifiable {
    case contactSheet, svgSpike

    var id: String { rawValue }

    static var requestedAtLaunch: DebugScreen? {
        let arguments = ProcessInfo.processInfo.arguments
        if arguments.contains("-contactSheet") { return .contactSheet }
        if arguments.contains("-svgSpike") { return .svgSpike }
        return nil
    }
}

/// Everything a preview needs: the real catalog, an empty in-memory store and a router.
extension View {
    func previewEnvironment(store: FriendStore = FriendStore(inMemory: true)) -> some View {
        let settings = AppSettings(defaults: UserDefaults(suiteName: "preview") ?? .standard)
        return self
            .environment(\.catalog, CatalogLoader.loadBundled())
            .environment(store)
            .environment(settings)
            .environment(SoundPlayer(settings: settings))
            .environment(AppRouter())
            .modelContainer(store.container)
    }
}
#endif

#Preview {
    RootView()
        .previewEnvironment()
}
