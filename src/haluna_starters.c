#include "global.h"
#include "event_data.h"
#include "haluna_starters.h"
#include "pokemon.h"
#include "string_util.h"
#include "constants/species.h"
#include "constants/vars.h"

// Haluna: the starter lines of every region in the lab, [region][grass, fire, water][stage].
// The rival's teams in src/data/trainers.party use the Alola lines; when the player picked a
// starter from another region, the rival gets the counter starter of that region instead.
static const u16 sStarterLines[HALUNA_STARTER_REGION_COUNT][3][3] =
{
    [HALUNA_STARTER_REGION_ALOLA] = {
        {SPECIES_ROWLET, SPECIES_DARTRIX, SPECIES_DECIDUEYE},
        {SPECIES_LITTEN, SPECIES_TORRACAT, SPECIES_INCINEROAR},
        {SPECIES_POPPLIO, SPECIES_BRIONNE, SPECIES_PRIMARINA},
    },
    [HALUNA_STARTER_REGION_KANTO] = {
        {SPECIES_BULBASAUR, SPECIES_IVYSAUR, SPECIES_VENUSAUR},
        {SPECIES_CHARMANDER, SPECIES_CHARMELEON, SPECIES_CHARIZARD},
        {SPECIES_SQUIRTLE, SPECIES_WARTORTLE, SPECIES_BLASTOISE},
    },
    [HALUNA_STARTER_REGION_JOHTO] = {
        {SPECIES_CHIKORITA, SPECIES_BAYLEEF, SPECIES_MEGANIUM},
        {SPECIES_CYNDAQUIL, SPECIES_QUILAVA, SPECIES_TYPHLOSION},
        {SPECIES_TOTODILE, SPECIES_CROCONAW, SPECIES_FERALIGATR},
    },
    [HALUNA_STARTER_REGION_HOENN] = {
        {SPECIES_TREECKO, SPECIES_GROVYLE, SPECIES_SCEPTILE},
        {SPECIES_TORCHIC, SPECIES_COMBUSKEN, SPECIES_BLAZIKEN},
        {SPECIES_MUDKIP, SPECIES_MARSHTOMP, SPECIES_SWAMPERT},
    },
    [HALUNA_STARTER_REGION_SINNOH] = {
        {SPECIES_TURTWIG, SPECIES_GROTLE, SPECIES_TORTERRA},
        {SPECIES_CHIMCHAR, SPECIES_MONFERNO, SPECIES_INFERNAPE},
        {SPECIES_PIPLUP, SPECIES_PRINPLUP, SPECIES_EMPOLEON},
    },
    [HALUNA_STARTER_REGION_UNOVA] = {
        {SPECIES_SNIVY, SPECIES_SERVINE, SPECIES_SERPERIOR},
        {SPECIES_TEPIG, SPECIES_PIGNITE, SPECIES_EMBOAR},
        {SPECIES_OSHAWOTT, SPECIES_DEWOTT, SPECIES_SAMUROTT},
    },
    [HALUNA_STARTER_REGION_KALOS] = {
        {SPECIES_CHESPIN, SPECIES_QUILLADIN, SPECIES_CHESNAUGHT},
        {SPECIES_FENNEKIN, SPECIES_BRAIXEN, SPECIES_DELPHOX},
        {SPECIES_FROAKIE, SPECIES_FROGADIER, SPECIES_GRENINJA},
    },
    [HALUNA_STARTER_REGION_GALAR] = {
        {SPECIES_GROOKEY, SPECIES_THWACKEY, SPECIES_RILLABOOM},
        {SPECIES_SCORBUNNY, SPECIES_RABOOT, SPECIES_CINDERACE},
        {SPECIES_SOBBLE, SPECIES_DRIZZILE, SPECIES_INTELEON},
    },
    [HALUNA_STARTER_REGION_PALDEA] = {
        {SPECIES_SPRIGATITO, SPECIES_FLORAGATO, SPECIES_MEOWSCARADA},
        {SPECIES_FUECOCO, SPECIES_CROCALOR, SPECIES_SKELEDIRGE},
        {SPECIES_QUAXLY, SPECIES_QUAXWELL, SPECIES_QUAQUAVAL},
    },
    [HALUNA_STARTER_REGION_PARTNER] = {   // Pikachu, Eevee, Alolan Vulpix
        {SPECIES_PIKACHU, SPECIES_PIKACHU, SPECIES_RAICHU_ALOLA},
        {SPECIES_EEVEE, SPECIES_EEVEE, SPECIES_ESPEON},
        {SPECIES_VULPIX_ALOLA, SPECIES_VULPIX_ALOLA, SPECIES_NINETALES_ALOLA},
    },
    [HALUNA_STARTER_REGION_HALUNA] = {    // two stages: the evolution stands in for the final stage too
        {SPECIES_KOKOLU, SPECIES_PALMAGON, SPECIES_PALMAGON},
        {SPECIES_FUNKINI, SPECIES_MAGMAROK, SPECIES_MAGMAROK},
        {SPECIES_MUSCHLI, SPECIES_KORALLON, SPECIES_KORALLON},
    },
};

u16 HalunaStarters_GetSpecies(u32 region, u32 line, u32 stage)
{
    if (region >= HALUNA_STARTER_REGION_COUNT || line >= 3 || stage >= 3)
        return SPECIES_NONE;
    return sStarterLines[region][line][stage];
}

// Swaps the Alola starter in a rival party for the same stage of the chosen region's line.
void HalunaStarters_AdaptRivalParty(struct Pokemon *party)
{
    u32 region = VarGet(VAR_HALUNA_STARTER_REGION);
    u32 i, line, stage;

    if (region == HALUNA_STARTER_REGION_ALOLA || region >= HALUNA_STARTER_REGION_COUNT)
        return;

    for (i = 0; i < PARTY_SIZE; i++)
    {
        u16 species = GetMonData(&party[i], MON_DATA_SPECIES);
        if (species == SPECIES_NONE)
            continue;
        for (line = 0; line < 3; line++)
        {
            for (stage = 0; stage < 3; stage++)
            {
                if (sStarterLines[HALUNA_STARTER_REGION_ALOLA][line][stage] == species)
                {
                    u16 newSpecies = sStarterLines[region][line][stage];
                    SetMonData(&party[i], MON_DATA_SPECIES, &newSpecies);
                    SetMonData(&party[i], MON_DATA_NICKNAME, GetSpeciesName(newSpecies));
                    GiveMonInitialMoveset(&party[i]);   // its own level-up moves, not the Alola starter's
                    CalculateMonStats(&party[i]);
                    line = 3;
                    break;
                }
            }
        }
    }
}

// Special for the lab: VAR_RESULT = the starter the professor gives Jonah, the one from the
// player's region that beats the player's pick (grass -> fire, fire -> water, water -> grass).
void HalunaStarters_GetRivalSpecies(void)
{
    u32 region = VarGet(VAR_HALUNA_STARTER_REGION);
    u32 line = (VarGet(VAR_HALUNA_STARTER) + 1) % 3;

    if (region >= HALUNA_STARTER_REGION_COUNT)
        region = HALUNA_STARTER_REGION_ALOLA;
    gSpecialVar_Result = sStarterLines[region][line][0];
}
