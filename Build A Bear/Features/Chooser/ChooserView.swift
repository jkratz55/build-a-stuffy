import SwiftUI

/// S2 — Pick a Friend: a wall of shelves with every animal. Tapping one puts it on the
/// pedestal; "Pick Me!" starts a new friend with it. See docs/SPEC.md §2.2.
struct ChooserView: View {
    @Environment(AppRouter.self) private var router
    @Environment(FriendStore.self) private var store
    @Environment(\.catalog) private var catalog
    @Environment(SoundPlayer.self) private var sound: SoundPlayer?

    @State private var selectedID: String?
    @State private var isDropTargeted = false
    @State private var attention = 0

    private let shelfRows = 2
    private let seatWidth: CGFloat = 168
    private let plankHeight: CGFloat = 26

    /// The animal on the pedestal. Starts as the first one so there is always a friend to see.
    private var selected: Animal? {
        selectedID.flatMap(catalog.animal) ?? catalog.animals.first
    }

    var body: some View {
        AdaptiveSplit(primaryFraction: 0.54) { _ in
            stage
        } secondary: { _ in
            VStack(spacing: 0) {
                shelves
                BigButton(title: "Pick Me!", systemImage: "heart.fill", action: pick)
                    .accessibilityIdentifier("chooser.pick")
                    .padding(.vertical, 18)
                    .disabled(selected == nil)
            }
            .background(Theme.cream)
        }
        .background(Theme.cream.ignoresSafeArea())
    }

    private var stage: some View {
        ZStack(alignment: .top) {
            if let selected {
                PlushieStage(
                    design: PlushieDesign(animalID: selected.id),
                    nameTag: selected.name,
                    attention: attention
                ) {
                    sound?.play(.giggle)
                }
            } else {
                Theme.peach
            }
            if isDropTargeted {
                // Shows where a dragged friend will land.
                RoundedRectangle(cornerRadius: 36)
                    .strokeBorder(Theme.sunshine, style: StrokeStyle(lineWidth: 8, dash: [18, 12]))
                    .padding(12)
                    .allowsHitTesting(false)
            }
            HStack(alignment: .top) {
                BackButton()
                Spacer()
                StepStones(current: .pick)
                Spacer()
                // Balances the back button so the stepping stones stay centred.
                Color.clear.frame(width: 76, height: 76)
            }
            .padding(16)
        }
        // A friend can also be picked up from the shelf and dropped on the pedestal.
        .dropDestination(for: String.self) { animalIDs, _ in
            guard let id = animalIDs.first, catalog.animal(id) != nil else { return false }
            select(id)
            return true
        } isTargeted: { isDropTargeted = $0 }
    }

    /// Two wooden shelves that scroll sideways together.
    private var shelves: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            LazyHGrid(rows: Array(repeating: GridItem(.flexible(), spacing: 0), count: shelfRows), spacing: 0) {
                ForEach(catalog.animals) { animal in
                    seat(for: animal)
                }
            }
            .padding(.horizontal, 12)
            .frame(minWidth: 0, maxHeight: .infinity)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        // The planks run the full width behind the grid, one at the bottom of each row.
        .background {
            VStack(spacing: 0) {
                ForEach(0..<shelfRows, id: \.self) { _ in
                    Color.clear
                    ShelfPlank()
                }
            }
        }
    }

    private func seat(for animal: Animal) -> some View {
        let isSelected = animal.id == selected?.id
        return Button {
            select(animal.id)
        } label: {
            VStack(spacing: 0) {
                Spacer(minLength: 0)
                AnimalThumbnail(animal: animal, width: 128)
                    .scaleEffect(isSelected ? 1.06 : 1, anchor: .bottom)
                    .background(alignment: .bottom) {
                        // A glow marks which friend is on the pedestal (never colour alone:
                        // it is also bigger).
                        Ellipse()
                            .fill(Theme.sunshine.opacity(isSelected ? 0.75 : 0))
                            .frame(width: 150, height: 150)
                            .blur(radius: 14)
                            .offset(y: -20)
                    }
                    // Stand on the plank: the art's ground line is a little above its bottom edge.
                    .padding(.bottom, plankHeight - 128 / Artboard.aspectRatio * (1 - Artboard.groundLine / Artboard.height))
            }
            .frame(width: seatWidth)
            .frame(maxHeight: .infinity)
            .contentShape(Rectangle())
        }
        .buttonStyle(SquishButtonStyle())
        .draggable(animal.id) {
            AnimalThumbnail(animal: animal, width: 128)
        }
        .accessibilityIdentifier("chooser.animal.\(animal.id)")
        .accessibilityLabel(animal.name)
        .accessibilityAddTraits(isSelected ? .isSelected : [])
    }

    private func select(_ animalID: String) {
        withAnimation(.spring(response: 0.4, dampingFraction: 0.65)) {
            selectedID = animalID
        }
        attention += 1
        sound?.play(.pop)
    }

    private func pick() {
        guard let selected else { return }
        let friend = store.createDraft(animalID: selected.id)
        router.show(.fluff(friend.id))
    }
}

#Preview {
    ChooserView()
        .previewEnvironment()
}
