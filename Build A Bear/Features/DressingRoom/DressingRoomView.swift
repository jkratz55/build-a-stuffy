import SwiftUI

/// S5 — the Dressing Room: the friend on stage beside a wardrobe of everything it can wear.
/// One tap puts something on, one tap takes it off. See docs/SPEC.md §2.2.
struct DressingRoomView: View {
    @Environment(AppRouter.self) private var router
    @Environment(\.catalog) private var catalog
    @Environment(SoundPlayer.self) private var sound: SoundPlayer?
    @State private var session: WorkshopSession
    @State private var category: WardrobeCategory
    @State private var sparkle = 0

    init(friend: SavedFriend, store: FriendStore, catalog: Catalog) {
        _session = State(initialValue: WorkshopSession(friend: friend, store: store, catalog: catalog))
        _category = State(initialValue: Self.categories(in: catalog).first ?? .tops)
    }

    /// The wardrobe tabs that have something in them, in display order.
    static func categories(in catalog: Catalog) -> [WardrobeCategory] {
        WardrobeCategory.allCases.filter { category in
            switch category {
            case .outfits: !catalog.outfits.isEmpty
            case .places: catalog.places.count > 1
            default: !catalog.items(in: category).isEmpty
            }
        }
    }

    var body: some View {
        AdaptiveSplit { _ in
            stage
        } secondary: { isWide in
            wardrobe(isWide: isWide)
        }
        .background(Theme.cream.ignoresSafeArea())
        .onDisappear { session.finishEditing() }
    }

    // MARK: Stage

    private var stage: some View {
        ZStack {
            PlushieStage(design: session.design, friendName: session.friend.name, sparkle: sparkle) {
                sound?.play(.giggle)
            }

            VStack {
                HStack(alignment: .top) {
                    BackButton()
                    Spacer()
                    if session.friend.isDraft {
                        StepStones(current: .dress)
                    }
                    Spacer()
                    RoundIconButton(systemImage: "checkmark", label: "Done", tint: Theme.mint, size: 88, action: done)
                        .accessibilityIdentifier("stage.done")
                        // The checkmark picture would otherwise be read as "selected".
                        .accessibilityRemoveTraits(.isSelected)
                }
                Spacer()
                HStack(alignment: .bottom) {
                    VStack(spacing: 14) {
                        RoundIconButton(systemImage: "arrow.uturn.backward", label: "Undo") {
                            change { session.undo() }
                        }
                        .disabled(!session.canUndo)
                        .accessibilityIdentifier("stage.undo")

                        RoundIconButton(systemImage: "trash.fill", label: "Take everything off", tint: Theme.sky) {
                            change { session.clear() }
                        }
                        .disabled(!session.isWearingAnything)
                        .accessibilityIdentifier("stage.clear")

                        RoundIconButton(systemImage: "dice.fill", label: "Surprise me", tint: Theme.bubblegum) {
                            change { session.surprise() }
                        }
                        .accessibilityIdentifier("stage.surprise")
                    }
                    Spacer()
                }
            }
            .padding(16)
        }
    }

    // MARK: Wardrobe

    private func wardrobe(isWide: Bool) -> some View {
        // The rail runs down the side when the wardrobe is beside the stage, across the top
        // when it is below.
        let layout = isWide ? AnyLayout(HStackLayout(spacing: 0)) : AnyLayout(VStackLayout(spacing: 0))
        return layout {
            rail(vertical: isWide)
            grid
        }
        .background(Theme.cream)
    }

    private func rail(vertical: Bool) -> some View {
        let stack = vertical ? AnyLayout(VStackLayout(spacing: 10)) : AnyLayout(HStackLayout(spacing: 10))
        return ScrollView(vertical ? .vertical : .horizontal, showsIndicators: false) {
            stack {
                ForEach(Self.categories(in: catalog), id: \.self) { tab in
                    Button {
                        sound?.play(.tap)
                        category = tab
                    } label: {
                        tabIcon(tab)
                            .frame(width: 68, height: 68)
                            .background(tab == category ? Theme.bubblegum : Theme.cream, in: .circle)
                            .overlay(Circle().strokeBorder(.white, lineWidth: tab == category ? 6 : 4))
                            .scaleEffect(tab == category ? 1.08 : 1)
                            .animation(.spring(response: 0.3, dampingFraction: 0.6), value: category)
                    }
                    .buttonStyle(SquishButtonStyle())
                    .accessibilityIdentifier("wardrobe.tab.\(tab.rawValue)")
                    .accessibilityLabel(Text(tab.title))
                    .accessibilityAddTraits(tab == category ? .isSelected : [])
                }
            }
            .padding(12)
        }
        .frame(maxWidth: vertical ? nil : .infinity, maxHeight: vertical ? .infinity : nil)
        .background(Theme.peach)
    }

    /// Tabs show a picture of what is inside: the first item of that kind.
    @ViewBuilder
    private func tabIcon(_ tab: WardrobeCategory) -> some View {
        switch tab {
        case .outfits:
            Image(systemName: "sparkles")
                .font(.system(size: 30, weight: .heavy))
                .foregroundStyle(Theme.cocoa)
        case .places:
            Image(systemName: "photo.fill")
                .font(.system(size: 28, weight: .heavy))
                .foregroundStyle(Theme.cocoa)
        default:
            if let first = catalog.items(in: tab).first {
                ItemThumbnail(item: first, side: 50)
            }
        }
    }

    private var grid: some View {
        ScrollView {
            // Outfit tiles show a whole look, so they get bigger tiles than single items.
            let tile = category == .outfits ? Theme.Metrics.tile * 1.4 : Theme.Metrics.tile
            LazyVGrid(columns: [GridItem(.adaptive(minimum: tile), spacing: 14)], spacing: 14) {
                switch category {
                case .outfits:
                    ForEach(catalog.outfits) { outfit in
                        WardrobeTile(isOn: session.isWearing(outfit), label: outfit.name) {
                            OutfitThumbnail(outfit: outfit, side: 144)
                        } action: {
                            change { session.toggle(outfit) }
                        }
                        .accessibilityIdentifier("wardrobe.outfit.\(outfit.id)")
                    }
                case .places:
                    ForEach(catalog.places) { place in
                        WardrobeTile(isOn: session.design.placeID == place.id, label: place.name, onValue: "chosen") {
                            Image(place.asset)
                                .resizable()
                                .scaledToFill()
                                .frame(width: 100, height: 100)
                                .clipShape(.rect(cornerRadius: 18))
                        } action: {
                            change { session.setPlace(place) }
                        }
                        .accessibilityIdentifier("wardrobe.place.\(place.id)")
                    }
                default:
                    ForEach(catalog.items(in: category)) { item in
                        WardrobeTile(isOn: session.isWearing(item), label: item.name) {
                            ItemThumbnail(item: item, side: 100)
                        } action: {
                            change { session.toggle(item) }
                        }
                        .accessibilityIdentifier("wardrobe.item.\(item.id)")
                    }
                }
            }
            .padding(16)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    // MARK: Actions

    /// Runs a look change inside the pop animation from docs/SPEC.md §4.7, with the sound
    /// and sparkles that go with it.
    private func change(_ body: () -> Void) {
        let before = session.design
        withAnimation(.spring(response: 0.35, dampingFraction: 0.62), body)
        let after = session.design
        guard after != before else { return }
        let putSomethingOn = after.equipped.contains { before.equipped[$0.key] != $0.value }
        if putSomethingOn {
            sparkle += 1
            sound?.play(.equip)
        } else if after.equipped != before.equipped {
            sound?.play(.unequip)
        } else {
            sound?.play(.tap)   // only the place changed
        }
    }

    private func done() {
        session.finishEditing()
        if session.friend.isDraft {
            router.show(.naming(session.friend.id))
        } else {
            router.back()
        }
    }
}

/// One square in the wardrobe grid. Worn things get a ring and a check — never colour alone.
private struct WardrobeTile<Picture: View>: View {
    let isOn: Bool
    let label: String
    /// What VoiceOver says when the tile is on.
    var onValue: LocalizedStringKey = "wearing"
    @ViewBuilder let picture: () -> Picture
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            picture()
                .frame(maxWidth: .infinity)
                .aspectRatio(1, contentMode: .fit)
                .background(isOn ? Theme.cream : Theme.peach, in: .rect(cornerRadius: Theme.Metrics.cornerRadius))
                .overlay(
                    RoundedRectangle(cornerRadius: Theme.Metrics.cornerRadius)
                        .strokeBorder(isOn ? Theme.bubblegum : .white, lineWidth: isOn ? 7 : 4)
                )
                .overlay(alignment: .topTrailing) {
                    if isOn {
                        Image(systemName: "checkmark")
                            .font(.system(size: 17, weight: .black))
                            .foregroundStyle(.white)
                            .frame(width: 34, height: 34)
                            .background(Theme.berry, in: .circle)
                            .overlay(Circle().strokeBorder(.white, lineWidth: 3))
                            .offset(x: 6, y: -6)
                            .transition(.scale.combined(with: .opacity))
                    }
                }
        }
        .buttonStyle(SquishButtonStyle())
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(label)
        .accessibilityValue(isOn ? Text(onValue) : Text(""))
        .accessibilityAddTraits(isOn ? [.isButton, .isSelected] : .isButton)
    }
}

extension WardrobeCategory {
    /// Spoken name of the wardrobe tab.
    var title: LocalizedStringKey {
        switch self {
        case .outfits: "Outfits"
        case .tops: "Tops"
        case .bottoms: "Bottoms"
        case .dresses: "Dresses and Costumes"
        case .shoes: "Shoes"
        case .hats: "Hats"
        case .glasses: "Glasses"
        case .neck: "Necklaces and Scarves"
        case .hold: "Things to Hold"
        case .back: "Wings and Capes"
        case .places: "Places"
        }
    }
}

#Preview {
    let store = FriendStore(inMemory: true)
    let catalog = CatalogLoader.loadBundled()
    let friend = store.createDraft(animalID: catalog.animals.first?.id ?? "")
    DressingRoomView(friend: friend, store: store, catalog: catalog)
        .previewEnvironment(store: store)
}
