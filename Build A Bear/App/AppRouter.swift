import Foundation
import Observation

/// Every screen that can be pushed on top of Home. See docs/SPEC.md §6.7.
enum Route: Hashable {
    case chooser
    case fluff(UUID)
    case charm(UUID)
    case dressing(UUID)
    case naming(UUID)
    case reveal(UUID)
    case shelf
    case visit(UUID)
    case settings
}

/// Owns the navigation path. Screens ask it to move; they never build paths themselves
/// except through `replaceAll`, which is for jumps like "finished — go to the shelf".
@Observable
final class AppRouter {
    var path: [Route] = []
    /// A friend to draw attention to on the shelf, set right after it is saved.
    var highlightedFriendID: UUID?

    func show(_ route: Route) {
        path.append(route)
    }

    func back() {
        if !path.isEmpty { path.removeLast() }
    }

    func home() {
        path.removeAll()
    }

    func replaceAll(with routes: [Route]) {
        path = routes
    }
}
