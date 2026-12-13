// Pokemon Legenden Haluna: what the island kings and queens give after a grand trial: a Mega Stone
// that fits the player's team and an egg with a legendary or Paradox Pokemon.
// Scripts and texts: data/scripts/haluna_arena_gifts.inc.
#include "global.h"
#include "caps.h"
#include "daycare.h"
#include "event_data.h"
#include "haluna_arena_gifts.h"
#include "item.h"
#include "pokedex.h"
#include "pokemon.h"
#include "pokemon_storage_system.h"
#include "random.h"
#include "script_pokemon_util.h"
#include "string_util.h"
#include "constants/items.h"
#include "constants/region_map_sections.h"

#define EGG_CYCLES       20   // one cycle is 128 steps: about 2500 steps, half of it with Flame Body
#define HATCH_LEVEL_GAP  10   // below the strongest Pokemon of the team
#define MIN_HATCH_LEVEL  5

// Every egg holds a legendary or a Paradox Pokemon, half of the time each, in every arena any of them.
// The legendary ones include the box covers and the mythical Pokemon, and the four Tapus. Only Haluna's
// own guardians are left out: they wait in the Guardian Shrine and on the islands.
static const u16 sLegendary[] =
{
    SPECIES_TAPU_KOKO, SPECIES_TAPU_LELE, SPECIES_TAPU_BULU, SPECIES_TAPU_FINI,
    SPECIES_ARTICUNO, SPECIES_ZAPDOS, SPECIES_MOLTRES, SPECIES_ARTICUNO_GALAR, SPECIES_ZAPDOS_GALAR,
    SPECIES_MOLTRES_GALAR, SPECIES_RAIKOU, SPECIES_ENTEI, SPECIES_SUICUNE, SPECIES_REGIROCK,
    SPECIES_REGICE, SPECIES_REGISTEEL, SPECIES_LATIAS, SPECIES_LATIOS, SPECIES_UXIE,
    SPECIES_MESPRIT, SPECIES_AZELF, SPECIES_HEATRAN, SPECIES_REGIGIGAS, SPECIES_CRESSELIA,
    SPECIES_COBALION, SPECIES_TERRAKION, SPECIES_VIRIZION, SPECIES_TORNADUS, SPECIES_THUNDURUS,
    SPECIES_LANDORUS, SPECIES_TYPE_NULL, SPECIES_KUBFU, SPECIES_REGIELEKI, SPECIES_REGIDRAGO,
    SPECIES_GLASTRIER, SPECIES_SPECTRIER, SPECIES_ENAMORUS, SPECIES_WO_CHIEN, SPECIES_CHIEN_PAO,
    SPECIES_TING_LU, SPECIES_CHI_YU, SPECIES_OKIDOGI, SPECIES_MUNKIDORI, SPECIES_FEZANDIPITI,
    SPECIES_OGERPON, SPECIES_MEWTWO, SPECIES_MEW, SPECIES_LUGIA, SPECIES_HO_OH,
    SPECIES_CELEBI, SPECIES_KYOGRE, SPECIES_GROUDON, SPECIES_RAYQUAZA, SPECIES_JIRACHI,
    SPECIES_DEOXYS_NORMAL, SPECIES_DIALGA, SPECIES_PALKIA, SPECIES_GIRATINA_ALTERED, SPECIES_PHIONE,
    SPECIES_MANAPHY, SPECIES_DARKRAI, SPECIES_SHAYMIN_LAND, SPECIES_ARCEUS_NORMAL, SPECIES_VICTINI,
    SPECIES_RESHIRAM, SPECIES_ZEKROM, SPECIES_KYUREM, SPECIES_KELDEO_ORDINARY, SPECIES_MELOETTA_ARIA,
    SPECIES_GENESECT, SPECIES_XERNEAS, SPECIES_YVELTAL, SPECIES_ZYGARDE_50, SPECIES_DIANCIE,
    SPECIES_HOOPA_CONFINED, SPECIES_VOLCANION, SPECIES_COSMOG, SPECIES_SOLGALEO, SPECIES_LUNALA,
    SPECIES_NECROZMA, SPECIES_MAGEARNA, SPECIES_MARSHADOW, SPECIES_ZERAORA, SPECIES_MELTAN,
    SPECIES_ZACIAN_HERO, SPECIES_ZAMAZENTA_HERO, SPECIES_ETERNATUS, SPECIES_ZARUDE, SPECIES_CALYREX,
    SPECIES_KORAIDON, SPECIES_MIRAIDON, SPECIES_TERAPAGOS, SPECIES_PECHARUNT,
};

static const u16 sParadox[] =
{
    SPECIES_GREAT_TUSK, SPECIES_SCREAM_TAIL, SPECIES_BRUTE_BONNET, SPECIES_FLUTTER_MANE, SPECIES_SLITHER_WING,
    SPECIES_SANDY_SHOCKS, SPECIES_ROARING_MOON, SPECIES_WALKING_WAKE, SPECIES_GOUGING_FIRE, SPECIES_RAGING_BOLT,
    SPECIES_IRON_TREADS, SPECIES_IRON_BUNDLE, SPECIES_IRON_HANDS, SPECIES_IRON_JUGULIS, SPECIES_IRON_MOTH,
    SPECIES_IRON_THORNS, SPECIES_IRON_VALIANT, SPECIES_IRON_LEAVES, SPECIES_IRON_BOULDER, SPECIES_IRON_CROWN,
};

// if no Pokemon of the team can use one: stones for Pokemon that live in Haluna, the arena's own one first
static const struct { u16 species, item; } sStones[] =
{
    {SPECIES_SHARPEDO,    ITEM_SHARPEDONITE},
    {SPECIES_GOLURK,      ITEM_GOLURKITE},
    {SPECIES_PYROAR,      ITEM_PYROARITE},
    {SPECIES_GYARADOS,    ITEM_GYARADOSITE},
    {SPECIES_SCOVILLAIN,  ITEM_SCOVILLAINITE},
    {SPECIES_TYRANITAR,   ITEM_TYRANITARITE},
    {SPECIES_METAGROSS,   ITEM_METAGROSSITE},
    {SPECIES_CLEFABLE,    ITEM_CLEFABLITE},
    {SPECIES_SABLEYE,     ITEM_SABLENITE},
    {SPECIES_GARCHOMP,    ITEM_GARCHOMPITE},
    {SPECIES_SALAMENCE,   ITEM_SALAMENCITE},
    {SPECIES_DRAGONITE,   ITEM_DRAGONINITE},
    {SPECIES_GLALIE,      ITEM_GLALITITE},
    {SPECIES_EELEKTROSS,  ITEM_EELEKTROSSITE},
    {SPECIES_GOLISOPOD,   ITEM_GOLISOPITE},
    {SPECIES_BAXCALIBUR,  ITEM_BAXCALIBRITE},
};

// Falko gives the partner's stone together with the Mega Ring, so nobody gets it before that.
static const u16 sPartnerStones[] =
{
    ITEM_VENUSAURITE, ITEM_CHARIZARDITE_X, ITEM_CHARIZARDITE_Y, ITEM_BLASTOISINITE, ITEM_MEGANIUMITE,
    ITEM_FERALIGITE, ITEM_SCEPTILITE, ITEM_BLAZIKENITE, ITEM_SWAMPERTITE, ITEM_EMBOARITE,
    ITEM_CHESNAUGHTITE, ITEM_DELPHOXITE, ITEM_GRENINJITE, ITEM_RAICHUNITE_X, ITEM_RAICHUNITE_Y,
};

static bool32 Owned(enum Item item)
{
    u32 i;

    if (CheckBagHasItem(item, 1) || CheckPCHasItem(item, 1))
        return TRUE;
    for (i = 0; i < PARTY_SIZE; i++)
        if (GetMonData(&gParties[B_TRAINER_PLAYER][i], MON_DATA_HELD_ITEM) == item)
            return TRUE;
    return FALSE;
}

static bool32 CanGive(enum Item item)
{
    u32 i;

    if (Owned(item))
        return FALSE;
    for (i = 0; i < ARRAY_COUNT(sPartnerStones) && !CheckBagHasItem(ITEM_MEGA_RING, 1); i++)
        if (sPartnerStones[i] == item)
            return FALSE;
    return TRUE;
}

// the stone of a species or of what it evolves into
static enum Item StoneFor(enum Species species, enum Species *holder, u32 depth)
{
    const struct FormChange *change = GetSpeciesFormChanges(species);
    const struct Evolution *evo = GetSpeciesEvolutions(species);
    u32 i;

    for (i = 0; change != NULL && change[i].method != FORM_CHANGE_TERMINATOR; i++)
    {
        if (change[i].method == FORM_CHANGE_BATTLE_MEGA_EVOLUTION_ITEM && CanGive(change[i].param1))
        {
            *holder = species;
            return change[i].param1;
        }
    }
    for (i = 0; evo != NULL && depth < 2 && evo[i].method != EVOLUTIONS_END; i++)
    {
        enum Item item = StoneFor(evo[i].targetSpecies, holder, depth + 1);
        if (item != ITEM_NONE)
            return item;
    }
    return ITEM_NONE;
}

// VAR_0x8004 = arena (0-7); the item, with the name of its Pokemon in STR_VAR_1
u16 HalunaArenaGift_Stone(void)
{
    enum Species holder = SPECIES_NONE;
    enum Item item = ITEM_NONE;
    u32 i;

    for (i = 0; i < PARTY_SIZE && item == ITEM_NONE; i++)
    {
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][i];
        if (GetMonData(mon, MON_DATA_SPECIES) != SPECIES_NONE && !GetMonData(mon, MON_DATA_IS_EGG))
            item = StoneFor(GetMonData(mon, MON_DATA_SPECIES), &holder, 0);
    }
    for (i = 0; i < ARRAY_COUNT(sStones) && item == ITEM_NONE; i++)
    {
        u32 k = (i + gSpecialVar_0x8004) % ARRAY_COUNT(sStones);
        if (CanGive(sStones[k].item))
        {
            item = sStones[k].item;
            holder = sStones[k].species;
        }
    }
    if (item != ITEM_NONE)
        StringCopy(gStringVar1, GetSpeciesName(holder));
    return item;
}

static bool32 IsEggOf(struct BoxPokemon *mon, enum Species species)
{
    return GetBoxMonData(mon, MON_DATA_SPECIES) == species && GetBoxMonData(mon, MON_DATA_IS_EGG);
}

// caught or hatched before, or still waiting in an egg
static bool32 AlreadyHas(enum Species species)
{
    u32 i;

    if (GetSetPokedexFlag(SpeciesToNationalPokedexNum(species), FLAG_GET_CAUGHT))
        return TRUE;
    for (i = 0; i < PARTY_SIZE; i++)
        if (IsEggOf(&gParties[B_TRAINER_PLAYER][i].box, species))
            return TRUE;
    for (i = 0; i < TOTAL_BOXES_COUNT * IN_BOX_COUNT; i++)
        if (IsEggOf(&gPokemonStoragePtr->boxes[i / IN_BOX_COUNT][i % IN_BOX_COUNT], species))
            return TRUE;
    return FALSE;
}

// any one the player does not have yet
static enum Species RandomNewSpecies(const u16 *list, u32 count)
{
    u32 i, start = Random() % count;

    for (i = 0; i < 4 * count; i++)
    {
        enum Species species = list[Random() % count];
        if (!AlreadyHas(species))
            return species;
    }
    for (i = 0; i < count; i++)
        if (!AlreadyHas(list[(start + i) % count]))
            return list[(start + i) % count];
    return SPECIES_NONE;
}

enum Species HalunaArenaGift_EggSpecies(void)
{
    u32 paradox = Random() % 2;
    enum Species species = paradox ? RandomNewSpecies(sParadox, ARRAY_COUNT(sParadox))
                                   : RandomNewSpecies(sLegendary, ARRAY_COUNT(sLegendary));

    if (species == SPECIES_NONE)   // all of that kind are there already
        species = paradox ? RandomNewSpecies(sLegendary, ARRAY_COUNT(sLegendary))
                          : RandomNewSpecies(sParadox, ARRAY_COUNT(sParadox));
    if (species == SPECIES_NONE)
        species = sLegendary[Random() % ARRAY_COUNT(sLegendary)];
    return species;
}

// MON_GIVEN_TO_PARTY, MON_GIVEN_TO_PC or MON_CANT_GIVE
u16 HalunaArenaGift_Egg(void)
{
    struct Pokemon mon;
    u32 cycles = EGG_CYCLES;
    metloc_u8_t place = METLOC_FATEFUL_ENCOUNTER;

    CreateEgg(&mon, HalunaArenaGift_EggSpecies(), FALSE);
    SetMonData(&mon, MON_DATA_FRIENDSHIP, &cycles);
    SetMonData(&mon, MON_DATA_MET_LOCATION, &place);
    return GiveCapturedMonToPlayer(&mon);
}

// Legendary and Paradox Pokemon do not hatch at level 1 but a little below the rest of the team.
void HalunaArenaGift_SetHatchLevel(struct Pokemon *mon)
{
    const struct SpeciesInfo *info = &gSpeciesInfo[GetMonData(mon, MON_DATA_SPECIES)];
    u32 i, exp, level = 0;

    if (!info->isParadox && !info->isSubLegendary && !info->isRestrictedLegendary && !info->isMythical)
        return;
    for (i = 0; i < PARTY_SIZE; i++)
    {
        struct Pokemon *other = &gParties[B_TRAINER_PLAYER][i];
        if (other != mon && GetMonData(other, MON_DATA_SPECIES) != SPECIES_NONE && !GetMonData(other, MON_DATA_IS_EGG))
            level = max(level, GetMonData(other, MON_DATA_LEVEL));
    }
    level = min(level, GetCurrentLevelCap());
    level = level > MIN_HATCH_LEVEL + HATCH_LEVEL_GAP ? level - HATCH_LEVEL_GAP : MIN_HATCH_LEVEL;
    exp = gExperienceTables[info->growthRate][level];
    SetMonData(mon, MON_DATA_EXP, &exp);
    CalculateMonStats(mon);
    GiveMonInitialMoveset(mon);
}
