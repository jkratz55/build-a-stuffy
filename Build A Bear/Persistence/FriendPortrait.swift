import SwiftUI
import UIKit

/// A still picture of a friend in front of its place, used for shelf thumbnails.
struct FriendPortrait: View {
    let design: PlushieDesign
    @Environment(\.catalog) private var catalog

    var body: some View {
        GeometryReader { geometry in
            ZStack(alignment: .bottom) {
                if let asset = (catalog.place(design.placeID) ?? catalog.place(PlushieDesign.defaultPlaceID))?.asset {
                    Image(asset)
                        .resizable()
                        .scaledToFill()
                        .frame(width: geometry.size.width, height: geometry.size.height)
                        .clipped()
                } else {
                    Theme.peach
                }
                PlushieView(design: design)
                    .padding(.top, geometry.size.height * 0.04)
            }
        }
    }

    /// Size of the stored thumbnail in pixels (docs/SPEC.md §6.6).
    static let pixelSize = CGSize(width: 600, height: 800)

    /// Renders the portrait to PNG data. Returns nil if rendering fails.
    static func png(design: PlushieDesign, catalog: Catalog) -> Data? {
        let scale: CGFloat = 2
        let renderer = ImageRenderer(
            content: FriendPortrait(design: design)
                .frame(width: pixelSize.width / scale, height: pixelSize.height / scale)
                .environment(\.catalog, catalog)
        )
        renderer.scale = scale
        return renderer.uiImage?.pngData()
    }
}

extension FriendStore {
    /// Re-renders a friend's shelf picture from its current look.
    func refreshThumbnail(for friend: SavedFriend, catalog: Catalog) {
        setThumbnail(FriendPortrait.png(design: friend.design(in: catalog), catalog: catalog), for: friend)
    }
}

#Preview {
    let catalog = CatalogLoader.loadBundled()
    FriendPortrait(design: PlushieDesign(animalID: catalog.animals.first?.id ?? ""))
        .frame(width: 300, height: 400)
        .environment(\.catalog, catalog)
}
