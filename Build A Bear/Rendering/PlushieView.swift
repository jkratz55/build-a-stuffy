import SwiftUI

/// Draws a friend by stacking its art layers. This is the only place the plush is
/// composited — the stage, thumbnails, shelf and photo export all reuse it.
///
/// Every layer is a full-artboard image (docs/SPEC.md §4.3), so compositing is nothing
/// more than drawing them all in the same 2:3 frame in band order.
struct PlushieView: View {
    let design: PlushieDesign
    /// The friend's own name, when it has one, for the spoken description.
    var friendName: String?
    @Environment(\.catalog) private var catalog
    @Environment(\.motionReduced) private var reduceMotion

    var body: some View {
        let layers = LayerResolver.layers(for: design, catalog: catalog)
        ZStack {
            ForEach(Array(layers.enumerated()), id: \.element.id) { index, layer in
                Image(layer.asset)
                    .resizable()
                    .interpolation(.high)
                    // Keeps the stacking order stable while layers animate in and out.
                    .zIndex(Double(layer.band.zOrder) + Double(index) / 1000)
                    .transition(transition(for: layer))
            }
        }
        .aspectRatio(Artboard.aspectRatio, contentMode: .fit)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(accessibilityDescription)
        .accessibilityIdentifier("plush")
    }

    /// Clothes pop in and shrink away; the animal itself only ever cross-fades.
    private func transition(for layer: ResolvedLayer) -> AnyTransition {
        if layer.band.isAnimal || reduceMotion {
            .opacity
        } else {
            .scale(scale: 0.6).combined(with: .opacity)
        }
    }

    private var accessibilityDescription: String {
        let kind = catalog.animal(design.animalID)?.name ?? String(localized: "Friend")
        let name = friendName?.trimmingCharacters(in: .whitespaces) ?? ""
        // "Biscuit the Honey Bear" once the friend has a name.
        let animal = name.isEmpty ? kind : String(localized: "\(name) the \(kind)")
        let worn = Slot.allCases
            .compactMap { design.itemID(in: $0) }
            .compactMap { catalog.item($0)?.name }
        guard !worn.isEmpty else { return animal }
        return String(localized: "\(animal), wearing \(worn.formatted(.list(type: .and)))")
    }
}

#Preview("Bare") {
    let catalog = CatalogLoader.loadBundled()
    PlushieView(design: PlushieDesign(animalID: catalog.animals.first?.id ?? ""))
        .padding()
        .background(Theme.cream)
        .environment(\.catalog, catalog)
}

#Preview("Dressed") {
    let catalog = CatalogLoader.loadBundled()
    var generator = SeededGenerator(seed: 7)
    let design = Wardrobe.surprise(
        for: PlushieDesign(animalID: catalog.animals.first?.id ?? ""),
        catalog: catalog,
        using: &generator
    )
    PlushieView(design: design)
        .padding()
        .background(Theme.cream)
        .environment(\.catalog, catalog)
}
