#if DEBUG
import SwiftUI

/// Art review screen (docs/SPEC.md §7.3): every animal, every animal in every outfit, every
/// single item on the first animal, and every wardrobe tile — all drawn with the real
/// `PlushieView`. Launch with `-contactSheet` to open it directly.
struct ContactSheetView: View {
    @Environment(\.catalog) private var catalog
    @Environment(\.dismiss) private var dismiss

    private let cell: CGFloat = 200

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 28) {
                header

                section("Animals") {
                    ForEach(catalog.animals) { animal in
                        plushCell(PlushieDesign(animalID: animal.id), caption: animal.name)
                    }
                }

                ForEach(catalog.outfits) { outfit in
                    section("Outfit: \(outfit.name)") {
                        ForEach(catalog.animals) { animal in
                            plushCell(
                                Wardrobe.apply(outfit, to: PlushieDesign(animalID: animal.id), catalog: catalog),
                                caption: animal.name
                            )
                        }
                    }
                }

                ForEach(catalog.animals) { animal in
                    section("Sample looks: \(animal.name)") {
                        ForEach(0..<6, id: \.self) { index in
                            plushCell(sampleLook(for: animal, index: index), caption: "Look \(index + 1)")
                        }
                    }
                }

                if let first = catalog.animals.first {
                    section("Every item on \(first.name)") {
                        ForEach(catalog.items) { item in
                            plushCell(
                                Wardrobe.putOn(item, in: PlushieDesign(animalID: first.id), catalog: catalog),
                                caption: "\(item.id) · \(item.slot.rawValue)"
                            )
                        }
                    }
                }

                section("Wardrobe tiles") {
                    ForEach(catalog.items) { item in
                        tile(caption: item.id) { ItemThumbnail(item: item, side: 120) }
                    }
                    ForEach(catalog.outfits) { outfit in
                        tile(caption: "outfit \(outfit.id)") { OutfitThumbnail(outfit: outfit, side: 120) }
                    }
                }

                section("On stage", minimum: 420) {
                    ForEach(catalog.places) { place in
                        if let animal = catalog.animals.first {
                            VStack(spacing: 6) {
                                PlushieStage(design: sampleLook(for: animal, index: 1, placeID: place.id))
                                    .frame(width: 420, height: 520)
                                    .clipShape(.rect(cornerRadius: Theme.Metrics.cornerRadius))
                                caption(place.id)
                            }
                        }
                    }
                }
            }
            .padding(24)
        }
        .background(Theme.cream)
    }

    private var header: some View {
        HStack {
            Text("Contact sheet")
                .font(Theme.font(34))
                .foregroundStyle(Theme.cocoa)
            Spacer()
            Text("\(catalog.animals.count) animals · \(catalog.items.count) items · \(catalog.outfits.count) outfits · \(catalog.places.count) places")
                .font(Theme.font(16, weight: .semibold))
                .foregroundStyle(Theme.cocoa.opacity(0.7))
            Button("Close") { dismiss() }
                .font(Theme.font(18))
                .buttonStyle(.borderedProminent)
                .tint(Theme.berry)
        }
    }

    /// A deterministic random look so the sheet is the same on every run.
    private func sampleLook(for animal: Animal, index: Int, placeID: String? = nil) -> PlushieDesign {
        var generator = SeededGenerator(seed: UInt64(index) &* 7919 &+ 11)
        var design = Wardrobe.surprise(for: PlushieDesign(animalID: animal.id), catalog: catalog, using: &generator)
        if let placeID { design.placeID = placeID }
        return design
    }

    private func section(_ title: String, minimum: CGFloat = 200, @ViewBuilder content: () -> some View) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(title)
                .font(Theme.font(22))
                .foregroundStyle(Theme.cocoa)
            LazyVGrid(columns: [GridItem(.adaptive(minimum: minimum), spacing: 12, alignment: .top)], alignment: .leading, spacing: 16) {
                content()
            }
        }
    }

    private func plushCell(_ design: PlushieDesign, caption text: String) -> some View {
        VStack(spacing: 6) {
            PlushieView(design: design)
                .frame(width: cell)
                .background(.white, in: .rect(cornerRadius: 16))
            caption(text)
        }
    }

    private func tile(caption text: String, @ViewBuilder content: () -> some View) -> some View {
        VStack(spacing: 6) {
            content()
                .background(Theme.peach, in: .rect(cornerRadius: Theme.Metrics.cornerRadius))
            caption(text)
        }
    }

    private func caption(_ text: String) -> some View {
        Text(text)
            .font(Theme.font(13, weight: .semibold))
            .foregroundStyle(Theme.cocoa.opacity(0.8))
            .lineLimit(1)
            .minimumScaleFactor(0.7)
    }
}

#Preview {
    ContactSheetView()
        .environment(\.catalog, CatalogLoader.loadBundled())
}
#endif
