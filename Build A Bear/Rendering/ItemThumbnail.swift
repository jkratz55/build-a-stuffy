import SwiftUI

/// Draws art layers cropped to a region of the artboard, scaled to fit the available
/// space. Used for wardrobe tiles, where an item is shown on its own with no animal.
struct CroppedArtView: View {
    let layers: [ResolvedLayer]
    /// Region of the 1000×1500 artboard to show.
    let crop: CGRect

    var body: some View {
        GeometryReader { geometry in
            let scale = min(geometry.size.width / crop.width, geometry.size.height / crop.height)
            ZStack {
                ForEach(layers) { layer in
                    Image(layer.asset)
                        .resizable()
                        .interpolation(.high)
                }
            }
            .frame(width: Artboard.width * scale, height: Artboard.height * scale)
            // Slide the artboard so the centre of the crop sits in the centre of the tile.
            .offset(
                x: (Artboard.width / 2 - crop.midX) * scale,
                y: (Artboard.height / 2 - crop.midY) * scale
            )
            .frame(width: geometry.size.width, height: geometry.size.height)
            .clipped()
        }
    }
}

/// A square picture of one wardrobe item. Rendered once to a bitmap and cached, so grids
/// of tiles scroll without re-drawing vector art.
struct ItemThumbnail: View {
    let item: WardrobeItem
    var side: CGFloat = Theme.Metrics.tile

    @Environment(\.displayScale) private var displayScale

    var body: some View {
        let layers = LayerResolver.layers(for: [item])
        Group {
            if let image = ThumbnailCache.shared.image(
                key: "item/\(item.id)", side: side, scale: displayScale,
                content: { CroppedArtView(layers: layers, crop: item.cropRect) }
            ) {
                Image(uiImage: image).resizable()
            } else {
                CroppedArtView(layers: layers, crop: item.cropRect)
            }
        }
        .frame(width: side, height: side)
        .accessibilityLabel(item.name)
    }
}

/// A square picture of a whole outfit: all its pieces together, with no animal.
struct OutfitThumbnail: View {
    let outfit: Outfit
    var side: CGFloat = Theme.Metrics.tile

    @Environment(\.catalog) private var catalog
    @Environment(\.displayScale) private var displayScale

    /// Wide enough for held items and tall enough for hats and shoes.
    private static let crop = CGRect(x: -215, y: 25, width: 1430, height: 1430)

    var body: some View {
        let layers = LayerResolver.layers(for: catalog.items(of: outfit))
        Group {
            if let image = ThumbnailCache.shared.image(
                key: "outfit/\(outfit.id)", side: side, scale: displayScale,
                content: { CroppedArtView(layers: layers, crop: Self.crop) }
            ) {
                Image(uiImage: image).resizable()
            } else {
                CroppedArtView(layers: layers, crop: Self.crop)
            }
        }
        .frame(width: side, height: side)
        .accessibilityLabel(outfit.name)
    }
}

#Preview {
    let catalog = CatalogLoader.loadBundled()
    ScrollView {
        LazyVGrid(columns: [GridItem(.adaptive(minimum: 120))], spacing: 12) {
            ForEach(catalog.items) { item in
                ItemThumbnail(item: item)
                    .background(Theme.peach, in: .rect(cornerRadius: Theme.Metrics.cornerRadius))
            }
        }
        .padding()
    }
    .background(Theme.cream)
    .environment(\.catalog, catalog)
}
