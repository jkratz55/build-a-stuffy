import SwiftUI
import UIKit

/// Renders small pictures of catalog content once and keeps the bitmaps in memory.
/// The system may evict entries under memory pressure; they are simply rendered again.
final class ThumbnailCache {
    static let shared = ThumbnailCache()

    private let cache = NSCache<NSString, UIImage>()

    init(countLimit: Int = 400) {
        cache.countLimit = countLimit
    }

    /// The cached bitmap for `key` at this size, rendering `content` the first time.
    /// Returns nil only if rendering fails, in which case the caller should draw live.
    func image<Content: View>(
        key: String,
        size: CGSize,
        scale: CGFloat,
        @ViewBuilder content: () -> Content
    ) -> UIImage? {
        let cacheKey = "\(key)@\(Int(size.width.rounded()))x\(Int(size.height.rounded()))@\(scale)" as NSString
        if let cached = cache.object(forKey: cacheKey) {
            return cached
        }
        let renderer = ImageRenderer(content: content().frame(width: size.width, height: size.height))
        renderer.scale = scale
        guard let image = renderer.uiImage else { return nil }
        cache.setObject(image, forKey: cacheKey)
        return image
    }

    /// Square convenience for wardrobe tiles.
    func image<Content: View>(
        key: String,
        side: CGFloat,
        scale: CGFloat,
        @ViewBuilder content: () -> Content
    ) -> UIImage? {
        image(key: key, size: CGSize(width: side, height: side), scale: scale, content: content)
    }

    /// Decodes stored image data (a friend's shelf picture) once per `key`. Include
    /// something that changes with the data, such as its modification date, in the key.
    func decoded(key: String, data: Data) -> UIImage? {
        let cacheKey = "data/\(key)" as NSString
        if let cached = cache.object(forKey: cacheKey) {
            return cached
        }
        guard let image = UIImage(data: data) else { return nil }
        cache.setObject(image, forKey: cacheKey)
        return image
    }

    func removeAll() {
        cache.removeAllObjects()
    }
}

/// A bare animal, rendered once and cached — for shelves that show many animals at once.
struct AnimalThumbnail: View {
    let animal: Animal
    var width: CGFloat = 150

    @Environment(\.catalog) private var catalog
    @Environment(\.displayScale) private var displayScale

    var body: some View {
        let size = CGSize(width: width, height: width / Artboard.aspectRatio)
        let design = PlushieDesign(animalID: animal.id)
        Group {
            if let image = ThumbnailCache.shared.image(
                key: "animal/\(animal.id)", size: size, scale: displayScale,
                content: { PlushieView(design: design).environment(\.catalog, catalog) }
            ) {
                Image(uiImage: image).resizable()
            } else {
                PlushieView(design: design)
            }
        }
        .frame(width: size.width, height: size.height)
        .accessibilityLabel(animal.name)
    }
}
