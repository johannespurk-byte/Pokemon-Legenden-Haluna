// Pokemon Legenden Haluna: the closing credits. German texts: tools/haluna_lang/de/credits.txt.
// 9 scenes share the pages (PAGE_COUNT / 9 each, see CheckChangeScene), and 57 pages fit the length
// of MUS_CREDITS, so keep the number of pages when you change something.
enum
{
    PAGE_TITLE,
    PAGE_GAME_BY,
    PAGE_STORY,
    PAGE_GRAPHICS,
    PAGE_MUSIC,
    PAGE_TEXTS,
    PAGE_ISLANDS_1,
    PAGE_ISLANDS_2,
    PAGE_ISLANDS_3,
    PAGE_ISLANDS_4,
    PAGE_CAST_1,
    PAGE_CAST_2,
    PAGE_CAST_3,
    PAGE_CAST_4,
    PAGE_CAST_5,
    PAGE_CAST_6,
    PAGE_CAST_7,
    PAGE_CAST_8,
    PAGE_STARTERS,
    PAGE_HALUNA_MONS,
    PAGE_ENGINE,
    PAGE_DECOMP,
    PAGE_ENGINE_TEAM_1,
    PAGE_ENGINE_TEAM_2,
    PAGE_ENGINE_TEAM_3,
    PAGE_ORIGINAL,
    PAGE_DIRECTOR,
    PAGE_ART_DIRECTOR,
    PAGE_WORLD_DIRECTOR,
    PAGE_LEAD_PROGRAMMER,
    PAGE_PROGRAMMERS_1,
    PAGE_PROGRAMMERS_2,
    PAGE_PROGRAMMERS_3,
    PAGE_PROGRAMMERS_4,
    PAGE_GRAPHIC_DESIGNERS_1,
    PAGE_GRAPHIC_DESIGNERS_2,
    PAGE_GRAPHIC_DESIGNERS_3,
    PAGE_MUSIC_COMPOSITION,
    PAGE_SOUND_EFFECTS,
    PAGE_GAME_DESIGNERS_1,
    PAGE_GAME_DESIGNERS_2,
    PAGE_GAME_DESIGNERS_3,
    PAGE_SCENARIO_PLOT,
    PAGE_SCENARIO,
    PAGE_SCRIPT_DESIGNERS,
    PAGE_MAP_DESIGNERS,
    PAGE_PKMN_DESIGNERS_1,
    PAGE_PKMN_DESIGNERS_2,
    PAGE_PKMN_DESIGNERS_3,
    PAGE_PKMN_DESIGNERS_4,
    PAGE_PRODUCERS,
    PAGE_EXECUTIVE_DIRECTOR,
    PAGE_EXECUTIVE_PRODUCERS_1,
    PAGE_EXECUTIVE_PRODUCERS_2,
    PAGE_THANKS,
    PAGE_DISCLAIMER,
    PAGE_GOODBYE,
    PAGE_COUNT
};

#define ENTRIES_PER_PAGE 5

static const u8 sCreditsText_EmptyString[] = _("");
static const u8 sCreditsText_POKeMONLEGENDSHALUNA[] = _("POKéMON LEGENDS HALUNA");
static const u8 sCreditsText_Credits[] = _("Credits");
static const u8 sCreditsText_AGameBy[] = _("A game by");
static const u8 sCreditsText_Wargun[] = _("Wargun");
static const u8 sCreditsText_StoryAndWorld[] = _("Story and world");
static const u8 sCreditsText_GraphicsAndHalunaPOKeMON[] = _("Graphics and Haluna POKéMON");
static const u8 sCreditsText_HalunaMusic[] = _("Haluna music");
static const u8 sCreditsText_EnglishAndGermanTexts[] = _("English and German texts");
static const u8 sCreditsText_TheHalunaArchipelago[] = _("The Haluna Archipelago");
static const u8 sCreditsText_Shellcove[] = _("Shellcove");
static const u8 sCreditsText_Palmgrove[] = _("Palmgrove");
static const u8 sCreditsText_Ashvale[] = _("Ashvale");
static const u8 sCreditsText_ThermalCity[] = _("Thermal City");
static const u8 sCreditsText_Falltop[] = _("Falltop");
static const u8 sCreditsText_Vineville[] = _("Vineville");
static const u8 sCreditsText_DunePost[] = _("Dune Post");
static const u8 sCreditsText_Starhaven[] = _("Starhaven");
static const u8 sCreditsText_Pearlton[] = _("Pearlton");
static const u8 sCreditsText_SkyPath[] = _("Sky Path");
static const u8 sCreditsText_SummitLeague[] = _("Summit League");
static const u8 sCreditsText_EmberCrater[] = _("Ember Crater");
static const u8 sCreditsText_JungleRuins[] = _("Jungle Ruins");
static const u8 sCreditsText_SaltCave[] = _("Salt Cave");
static const u8 sCreditsText_MoonGrotto[] = _("Moon Grotto");
static const u8 sCreditsText_TheNewCHAMPION[] = _("The new CHAMPION");
static const u8 sCreditsText_PLAYER[] = _("{PLAYER}");
static const u8 sCreditsText_FriendsFromShellcove[] = _("Friends from Shellcove");
static const u8 sCreditsText_Jonah[] = _("Jonah");
static const u8 sCreditsText_ProfessorMarino[] = _("Professor Marino");
static const u8 sCreditsText_KingsAndQueensOfTheIslands[] = _("Kings and queens of the islands");
static const u8 sCreditsText_Koralia[] = _("Koralia");
static const u8 sCreditsText_Sandro[] = _("Sandro");
static const u8 sCreditsText_Helios[] = _("Helios");
static const u8 sCreditsText_Falko[] = _("Falko");
static const u8 sCreditsText_Flora[] = _("Flora");
static const u8 sCreditsText_Rocco[] = _("Rocco");
static const u8 sCreditsText_Selene[] = _("Selene");
static const u8 sCreditsText_Perla[] = _("Perla");
static const u8 sCreditsText_ELITEFOUR[] = _("ELITE FOUR");
static const u8 sCreditsText_Nox[] = _("Nox");
static const u8 sCreditsText_Mara[] = _("Mara");
static const u8 sCreditsText_Borea[] = _("Borea");
static const u8 sCreditsText_Draco[] = _("Draco");
static const u8 sCreditsText_CHAMPIONOfTheSummitLeague[] = _("CHAMPION of the Summit League");
static const u8 sCreditsText_Aurelia[] = _("Aurelia");
static const u8 sCreditsText_TeamEbb[] = _("Team Ebb");
static const u8 sCreditsText_CaptainGraywhale[] = _("Captain Graywhale");
static const u8 sCreditsText_Marina[] = _("Marina");
static const u8 sCreditsText_PeopleOfTheIslands[] = _("People of the islands");
static const u8 sCreditsText_Liana[] = _("Liana");
static const u8 sCreditsText_Leilani[] = _("Leilani");
static const u8 sCreditsText_Keanu[] = _("Keanu");
static const u8 sCreditsText_Kai[] = _("Kai");
static const u8 sCreditsText_FirstPartnersFromHaluna[] = _("First partners from Haluna");
static const u8 sCreditsText_Kokolu[] = _("Kokolu");
static const u8 sCreditsText_Funkini[] = _("Funkini");
static const u8 sCreditsText_Muschli[] = _("Muschli");
static const u8 sCreditsText_NewInThePOKeDEX[] = _("New in the POKéDEX");
static const u8 sCreditsText_87HalunaPOKeMON[] = _("87 Haluna POKéMON");
static const u8 sCreditsText_GameEngine[] = _("Game engine");
static const u8 sCreditsText_PokeemeraldExpansion[] = _("pokeemerald-expansion");
static const u8 sCreditsText_RHHRomHackingHideout[] = _("RHH (Rom Hacking Hideout)");
static const u8 sCreditsText_DecompilationOfTheOriginal[] = _("Decompilation of the original");
static const u8 sCreditsText_Pokeemerald[] = _("pokeemerald");
static const u8 sCreditsText_Pret[] = _("pret");
static const u8 sCreditsText_PokeemeraldExpansionTeam[] = _("pokeemerald-expansion team");
static const u8 sCreditsText_AgustinGDLV[] = _("AgustinGDLV");
static const u8 sCreditsText_Alex[] = _("Alex");
static const u8 sCreditsText_Bassoonian[] = _("Bassoonian");
static const u8 sCreditsText_DizzyEggg[] = _("DizzyEggg");
static const u8 sCreditsText_Ghoulslash[] = _("ghoulslash");
static const u8 sCreditsText_Hedara90[] = _("hedara90");
static const u8 sCreditsText_MartinGriffin[] = _("Martin Griffin");
static const u8 sCreditsText_Pawkkie[] = _("Pawkkie");
static const u8 sCreditsText_PhilippAUER[] = _("Philipp AUER");
static const u8 sCreditsText_Tertu[] = _("tertu");
static const u8 sCreditsText_Psf[] = _("psf");
static const u8 sCreditsText_AndAllContributors[] = _("and all contributors");
static const u8 sCreditsText_BasedOn[] = _("Based on");
static const u8 sCreditsText_POKeMONEMERALDVERSION[] = _("POKéMON EMERALD VERSION");
static const u8 sCreditsText_ByGAMEFREAK[] = _("by GAME FREAK");
static const u8 sCreditsText_Director[] = _("Director");
static const u8 sCreditsText_ShigekiMorimoto[] = _("Shigeki Morimoto");
static const u8 sCreditsText_ArtDirector[] = _("Art Director");
static const u8 sCreditsText_KenSugimori[] = _("Ken Sugimori");
static const u8 sCreditsText_WorldDirector[] = _("World Director");
static const u8 sCreditsText_JunichiMasuda[] = _("Junichi Masuda");
static const u8 sCreditsText_LeadProgrammer[] = _("Lead Programmer");
static const u8 sCreditsText_HisashiSogabe[] = _("Hisashi Sogabe");
static const u8 sCreditsText_LeadGraphicArtist[] = _("Lead Graphic Artist");
static const u8 sCreditsText_MotofumiFujiwara[] = _("Motofumi Fujiwara");
static const u8 sCreditsText_Programmers[] = _("Programmers");
static const u8 sCreditsText_TomomichiOhta[] = _("Tomomichi Ohta");
static const u8 sCreditsText_NozomuSaito[] = _("Nozomu Saito");
static const u8 sCreditsText_AkitoMori[] = _("Akito Mori");
static const u8 sCreditsText_HiroyukiNakamura[] = _("Hiroyuki Nakamura");
static const u8 sCreditsText_MasaoTaya[] = _("Masao Taya");
static const u8 sCreditsText_SatoshiNohara[] = _("Satoshi Nohara");
static const u8 sCreditsText_MiyukiIwasawa[] = _("Miyuki Iwasawa");
static const u8 sCreditsText_YoshinoriMatsuda[] = _("Yoshinori Matsuda");
static const u8 sCreditsText_KeitaKagaya[] = _("Keita Kagaya");
static const u8 sCreditsText_TetsuyaWatanabe[] = _("Tetsuya Watanabe");
static const u8 sCreditsText_SosukeTamada[] = _("Sosuke Tamada");
static const u8 sCreditsText_TakenoriOhta[] = _("Takenori Ohta");
static const u8 sCreditsText_GraphicDesigners[] = _("Graphic Designers");
static const u8 sCreditsText_SatoshiOhta[] = _("Satoshi Ohta");
static const u8 sCreditsText_KenkichiToyama[] = _("Kenkichi Toyama");
static const u8 sCreditsText_AsukaIwashita[] = _("Asuka Iwashita");
static const u8 sCreditsText_TakaoUnno[] = _("Takao Unno");
static const u8 sCreditsText_HironobuYoshida[] = _("Hironobu Yoshida");
static const u8 sCreditsText_AimiTomita[] = _("Aimi Tomita");
static const u8 sCreditsText_KanakoEo[] = _("Kanako Eo");
static const u8 sCreditsText_MusicComposition[] = _("Music Composition");
static const u8 sCreditsText_GoIchinose[] = _("Go Ichinose");
static const u8 sCreditsText_MorikazuAoki[] = _("Morikazu Aoki");
static const u8 sCreditsText_HitomiSato[] = _("Hitomi Sato");
static const u8 sCreditsText_SoundEffectsPOKeMONVoices[] = _("Sound Effects & POKéMON Voices");
static const u8 sCreditsText_GameDesigners[] = _("Game Designers");
static const u8 sCreditsText_TeruyukiShimoyamada[] = _("Teruyuki Shimoyamada");
static const u8 sCreditsText_TakeshiKawachimaru[] = _("Takeshi Kawachimaru");
static const u8 sCreditsText_AkihitoTomisawa[] = _("Akihito Tomisawa");
static const u8 sCreditsText_SuguruNakatsui[] = _("Suguru Nakatsui");
static const u8 sCreditsText_TetsujiOhta[] = _("Tetsuji Ohta");
static const u8 sCreditsText_KenjiMatsushima[] = _("Kenji Matsushima");
static const u8 sCreditsText_KojiNishino[] = _("Koji Nishino");
static const u8 sCreditsText_ShigeruOhmori[] = _("Shigeru Ohmori");
static const u8 sCreditsText_TadashiTakahashi[] = _("Tadashi Takahashi");
static const u8 sCreditsText_ScenarioPlot[] = _("Scenario Plot");
static const u8 sCreditsText_Scenario[] = _("Scenario");
static const u8 sCreditsText_ToshinobuMatsumiya[] = _("Toshinobu Matsumiya");
static const u8 sCreditsText_ScriptDesigners[] = _("Script Designers");
static const u8 sCreditsText_MapDesigners[] = _("Map Designers");
static const u8 sCreditsText_POKeMONDesigners[] = _("POKéMON Designers");
static const u8 sCreditsText_AtsukoNishida[] = _("Atsuko Nishida");
static const u8 sCreditsText_MuneoSaito[] = _("Muneo Saito");
static const u8 sCreditsText_RenaYoshikawa[] = _("Rena Yoshikawa");
static const u8 sCreditsText_JunOkutani[] = _("Jun Okutani");
static const u8 sCreditsText_Producers[] = _("Producers");
static const u8 sCreditsText_HiroyukiJinnai[] = _("Hiroyuki Jinnai");
static const u8 sCreditsText_HitoshiYamagami[] = _("Hitoshi Yamagami");
static const u8 sCreditsText_GakujiNomoto[] = _("Gakuji Nomoto");
static const u8 sCreditsText_HiroakiTsuru[] = _("Hiroaki Tsuru");
static const u8 sCreditsText_ExecutiveDirector[] = _("Executive Director");
static const u8 sCreditsText_SatoshiTajiri[] = _("Satoshi Tajiri");
static const u8 sCreditsText_ExecutiveProducers[] = _("Executive Producers");
static const u8 sCreditsText_SatoruIwata[] = _("Satoru Iwata");
static const u8 sCreditsText_TsunekazIshihara[] = _("Tsunekaz Ishihara");
static const u8 sCreditsText_SpecialThanks[] = _("Special thanks");
static const u8 sCreditsText_ToTheRomHackingCommunity[] = _("to the rom hacking community");
static const u8 sCreditsText_AndToEveryoneWhoPlaysHaluna[] = _("and to everyone who plays Haluna");
static const u8 sCreditsText_HalunaIsAFreeFanProject[] = _("Haluna is a free fan project");
static const u8 sCreditsText_POKeMONBelongsToNintendo[] = _("POKéMON belongs to Nintendo,");
static const u8 sCreditsText_CreaturesIncAndGAMEFREAK[] = _("Creatures Inc. and GAME FREAK");
static const u8 sCreditsText_ThankYouForPlayingPLAYER[] = _("Thank you for playing, {PLAYER}!");
static const u8 sCreditsText_YourJourneyGoesOn[] = _("Your journey goes on:");
static const u8 sCreditsText_HalunaStillHasSecretsToFind[] = _("Haluna still has secrets to find");

static const struct CreditsEntry sCreditsEntry_EmptyString = {0, FALSE, sCreditsText_EmptyString};
static const struct CreditsEntry sCreditsEntry_POKeMONLEGENDSHALUNA = {0, TRUE, sCreditsText_POKeMONLEGENDSHALUNA};
static const struct CreditsEntry sCreditsEntry_Credits = {0, TRUE, sCreditsText_Credits};
static const struct CreditsEntry sCreditsEntry_AGameBy = {0, TRUE, sCreditsText_AGameBy};
static const struct CreditsEntry sCreditsEntry_Wargun = {0, FALSE, sCreditsText_Wargun};
static const struct CreditsEntry sCreditsEntry_StoryAndWorld = {0, TRUE, sCreditsText_StoryAndWorld};
static const struct CreditsEntry sCreditsEntry_GraphicsAndHalunaPOKeMON = {0, TRUE, sCreditsText_GraphicsAndHalunaPOKeMON};
static const struct CreditsEntry sCreditsEntry_HalunaMusic = {0, TRUE, sCreditsText_HalunaMusic};
static const struct CreditsEntry sCreditsEntry_EnglishAndGermanTexts = {0, TRUE, sCreditsText_EnglishAndGermanTexts};
static const struct CreditsEntry sCreditsEntry_TheHalunaArchipelago = {0, TRUE, sCreditsText_TheHalunaArchipelago};
static const struct CreditsEntry sCreditsEntry_Shellcove = {0, FALSE, sCreditsText_Shellcove};
static const struct CreditsEntry sCreditsEntry_Palmgrove = {0, FALSE, sCreditsText_Palmgrove};
static const struct CreditsEntry sCreditsEntry_Ashvale = {0, FALSE, sCreditsText_Ashvale};
static const struct CreditsEntry sCreditsEntry_ThermalCity = {0, FALSE, sCreditsText_ThermalCity};
static const struct CreditsEntry sCreditsEntry_Falltop = {0, FALSE, sCreditsText_Falltop};
static const struct CreditsEntry sCreditsEntry_Vineville = {0, FALSE, sCreditsText_Vineville};
static const struct CreditsEntry sCreditsEntry_DunePost = {0, FALSE, sCreditsText_DunePost};
static const struct CreditsEntry sCreditsEntry_Starhaven = {0, FALSE, sCreditsText_Starhaven};
static const struct CreditsEntry sCreditsEntry_Pearlton = {0, FALSE, sCreditsText_Pearlton};
static const struct CreditsEntry sCreditsEntry_SkyPath = {0, FALSE, sCreditsText_SkyPath};
static const struct CreditsEntry sCreditsEntry_SummitLeague = {0, FALSE, sCreditsText_SummitLeague};
static const struct CreditsEntry sCreditsEntry_EmberCrater = {0, FALSE, sCreditsText_EmberCrater};
static const struct CreditsEntry sCreditsEntry_JungleRuins = {0, FALSE, sCreditsText_JungleRuins};
static const struct CreditsEntry sCreditsEntry_SaltCave = {0, FALSE, sCreditsText_SaltCave};
static const struct CreditsEntry sCreditsEntry_MoonGrotto = {0, FALSE, sCreditsText_MoonGrotto};
static const struct CreditsEntry sCreditsEntry_TheNewCHAMPION = {0, TRUE, sCreditsText_TheNewCHAMPION};
static const struct CreditsEntry sCreditsEntry_PLAYER = {0, FALSE, sCreditsText_PLAYER};
static const struct CreditsEntry sCreditsEntry_FriendsFromShellcove = {0, TRUE, sCreditsText_FriendsFromShellcove};
static const struct CreditsEntry sCreditsEntry_Jonah = {0, FALSE, sCreditsText_Jonah};
static const struct CreditsEntry sCreditsEntry_ProfessorMarino = {0, FALSE, sCreditsText_ProfessorMarino};
static const struct CreditsEntry sCreditsEntry_KingsAndQueensOfTheIslands = {0, TRUE, sCreditsText_KingsAndQueensOfTheIslands};
static const struct CreditsEntry sCreditsEntry_Koralia = {0, FALSE, sCreditsText_Koralia};
static const struct CreditsEntry sCreditsEntry_Sandro = {0, FALSE, sCreditsText_Sandro};
static const struct CreditsEntry sCreditsEntry_Helios = {0, FALSE, sCreditsText_Helios};
static const struct CreditsEntry sCreditsEntry_Falko = {0, FALSE, sCreditsText_Falko};
static const struct CreditsEntry sCreditsEntry_Flora = {0, FALSE, sCreditsText_Flora};
static const struct CreditsEntry sCreditsEntry_Rocco = {0, FALSE, sCreditsText_Rocco};
static const struct CreditsEntry sCreditsEntry_Selene = {0, FALSE, sCreditsText_Selene};
static const struct CreditsEntry sCreditsEntry_Perla = {0, FALSE, sCreditsText_Perla};
static const struct CreditsEntry sCreditsEntry_ELITEFOUR = {0, TRUE, sCreditsText_ELITEFOUR};
static const struct CreditsEntry sCreditsEntry_Nox = {0, FALSE, sCreditsText_Nox};
static const struct CreditsEntry sCreditsEntry_Mara = {0, FALSE, sCreditsText_Mara};
static const struct CreditsEntry sCreditsEntry_Borea = {0, FALSE, sCreditsText_Borea};
static const struct CreditsEntry sCreditsEntry_Draco = {0, FALSE, sCreditsText_Draco};
static const struct CreditsEntry sCreditsEntry_CHAMPIONOfTheSummitLeague = {0, TRUE, sCreditsText_CHAMPIONOfTheSummitLeague};
static const struct CreditsEntry sCreditsEntry_Aurelia = {0, FALSE, sCreditsText_Aurelia};
static const struct CreditsEntry sCreditsEntry_TeamEbb = {0, TRUE, sCreditsText_TeamEbb};
static const struct CreditsEntry sCreditsEntry_CaptainGraywhale = {0, FALSE, sCreditsText_CaptainGraywhale};
static const struct CreditsEntry sCreditsEntry_Marina = {0, FALSE, sCreditsText_Marina};
static const struct CreditsEntry sCreditsEntry_PeopleOfTheIslands = {0, TRUE, sCreditsText_PeopleOfTheIslands};
static const struct CreditsEntry sCreditsEntry_Liana = {0, FALSE, sCreditsText_Liana};
static const struct CreditsEntry sCreditsEntry_Leilani = {0, FALSE, sCreditsText_Leilani};
static const struct CreditsEntry sCreditsEntry_Keanu = {0, FALSE, sCreditsText_Keanu};
static const struct CreditsEntry sCreditsEntry_Kai = {0, FALSE, sCreditsText_Kai};
static const struct CreditsEntry sCreditsEntry_FirstPartnersFromHaluna = {0, TRUE, sCreditsText_FirstPartnersFromHaluna};
static const struct CreditsEntry sCreditsEntry_Kokolu = {0, FALSE, sCreditsText_Kokolu};
static const struct CreditsEntry sCreditsEntry_Funkini = {0, FALSE, sCreditsText_Funkini};
static const struct CreditsEntry sCreditsEntry_Muschli = {0, FALSE, sCreditsText_Muschli};
static const struct CreditsEntry sCreditsEntry_NewInThePOKeDEX = {0, TRUE, sCreditsText_NewInThePOKeDEX};
static const struct CreditsEntry sCreditsEntry_87HalunaPOKeMON = {0, FALSE, sCreditsText_87HalunaPOKeMON};
static const struct CreditsEntry sCreditsEntry_GameEngine = {0, TRUE, sCreditsText_GameEngine};
static const struct CreditsEntry sCreditsEntry_PokeemeraldExpansion = {0, FALSE, sCreditsText_PokeemeraldExpansion};
static const struct CreditsEntry sCreditsEntry_RHHRomHackingHideout = {0, FALSE, sCreditsText_RHHRomHackingHideout};
static const struct CreditsEntry sCreditsEntry_DecompilationOfTheOriginal = {0, TRUE, sCreditsText_DecompilationOfTheOriginal};
static const struct CreditsEntry sCreditsEntry_Pokeemerald = {0, FALSE, sCreditsText_Pokeemerald};
static const struct CreditsEntry sCreditsEntry_Pret = {0, FALSE, sCreditsText_Pret};
static const struct CreditsEntry sCreditsEntry_PokeemeraldExpansionTeam = {0, TRUE, sCreditsText_PokeemeraldExpansionTeam};
static const struct CreditsEntry sCreditsEntry_AgustinGDLV = {0, FALSE, sCreditsText_AgustinGDLV};
static const struct CreditsEntry sCreditsEntry_Alex = {0, FALSE, sCreditsText_Alex};
static const struct CreditsEntry sCreditsEntry_Bassoonian = {0, FALSE, sCreditsText_Bassoonian};
static const struct CreditsEntry sCreditsEntry_DizzyEggg = {0, FALSE, sCreditsText_DizzyEggg};
static const struct CreditsEntry sCreditsEntry_Ghoulslash = {0, FALSE, sCreditsText_Ghoulslash};
static const struct CreditsEntry sCreditsEntry_Hedara90 = {0, FALSE, sCreditsText_Hedara90};
static const struct CreditsEntry sCreditsEntry_MartinGriffin = {0, FALSE, sCreditsText_MartinGriffin};
static const struct CreditsEntry sCreditsEntry_Pawkkie = {0, FALSE, sCreditsText_Pawkkie};
static const struct CreditsEntry sCreditsEntry_PhilippAUER = {0, FALSE, sCreditsText_PhilippAUER};
static const struct CreditsEntry sCreditsEntry_Tertu = {0, FALSE, sCreditsText_Tertu};
static const struct CreditsEntry sCreditsEntry_Psf = {0, FALSE, sCreditsText_Psf};
static const struct CreditsEntry sCreditsEntry_AndAllContributors = {0, FALSE, sCreditsText_AndAllContributors};
static const struct CreditsEntry sCreditsEntry_BasedOn = {0, TRUE, sCreditsText_BasedOn};
static const struct CreditsEntry sCreditsEntry_POKeMONEMERALDVERSION = {0, FALSE, sCreditsText_POKeMONEMERALDVERSION};
static const struct CreditsEntry sCreditsEntry_ByGAMEFREAK = {0, FALSE, sCreditsText_ByGAMEFREAK};
static const struct CreditsEntry sCreditsEntry_Director = {0, TRUE, sCreditsText_Director};
static const struct CreditsEntry sCreditsEntry_ShigekiMorimoto = {0, FALSE, sCreditsText_ShigekiMorimoto};
static const struct CreditsEntry sCreditsEntry_ArtDirector = {0, TRUE, sCreditsText_ArtDirector};
static const struct CreditsEntry sCreditsEntry_KenSugimori = {0, FALSE, sCreditsText_KenSugimori};
static const struct CreditsEntry sCreditsEntry_WorldDirector = {0, TRUE, sCreditsText_WorldDirector};
static const struct CreditsEntry sCreditsEntry_JunichiMasuda = {0, FALSE, sCreditsText_JunichiMasuda};
static const struct CreditsEntry sCreditsEntry_LeadProgrammer = {0, TRUE, sCreditsText_LeadProgrammer};
static const struct CreditsEntry sCreditsEntry_HisashiSogabe = {0, FALSE, sCreditsText_HisashiSogabe};
static const struct CreditsEntry sCreditsEntry_LeadGraphicArtist = {0, TRUE, sCreditsText_LeadGraphicArtist};
static const struct CreditsEntry sCreditsEntry_MotofumiFujiwara = {0, FALSE, sCreditsText_MotofumiFujiwara};
static const struct CreditsEntry sCreditsEntry_Programmers = {0, TRUE, sCreditsText_Programmers};
static const struct CreditsEntry sCreditsEntry_TomomichiOhta = {0, FALSE, sCreditsText_TomomichiOhta};
static const struct CreditsEntry sCreditsEntry_NozomuSaito = {0, FALSE, sCreditsText_NozomuSaito};
static const struct CreditsEntry sCreditsEntry_AkitoMori = {0, FALSE, sCreditsText_AkitoMori};
static const struct CreditsEntry sCreditsEntry_HiroyukiNakamura = {0, FALSE, sCreditsText_HiroyukiNakamura};
static const struct CreditsEntry sCreditsEntry_MasaoTaya = {0, FALSE, sCreditsText_MasaoTaya};
static const struct CreditsEntry sCreditsEntry_SatoshiNohara = {0, FALSE, sCreditsText_SatoshiNohara};
static const struct CreditsEntry sCreditsEntry_MiyukiIwasawa = {0, FALSE, sCreditsText_MiyukiIwasawa};
static const struct CreditsEntry sCreditsEntry_YoshinoriMatsuda = {0, FALSE, sCreditsText_YoshinoriMatsuda};
static const struct CreditsEntry sCreditsEntry_KeitaKagaya = {0, FALSE, sCreditsText_KeitaKagaya};
static const struct CreditsEntry sCreditsEntry_TetsuyaWatanabe = {0, FALSE, sCreditsText_TetsuyaWatanabe};
static const struct CreditsEntry sCreditsEntry_SosukeTamada = {0, FALSE, sCreditsText_SosukeTamada};
static const struct CreditsEntry sCreditsEntry_TakenoriOhta = {0, FALSE, sCreditsText_TakenoriOhta};
static const struct CreditsEntry sCreditsEntry_GraphicDesigners = {0, TRUE, sCreditsText_GraphicDesigners};
static const struct CreditsEntry sCreditsEntry_SatoshiOhta = {0, FALSE, sCreditsText_SatoshiOhta};
static const struct CreditsEntry sCreditsEntry_KenkichiToyama = {0, FALSE, sCreditsText_KenkichiToyama};
static const struct CreditsEntry sCreditsEntry_AsukaIwashita = {0, FALSE, sCreditsText_AsukaIwashita};
static const struct CreditsEntry sCreditsEntry_TakaoUnno = {0, FALSE, sCreditsText_TakaoUnno};
static const struct CreditsEntry sCreditsEntry_HironobuYoshida = {0, FALSE, sCreditsText_HironobuYoshida};
static const struct CreditsEntry sCreditsEntry_AimiTomita = {0, FALSE, sCreditsText_AimiTomita};
static const struct CreditsEntry sCreditsEntry_KanakoEo = {0, FALSE, sCreditsText_KanakoEo};
static const struct CreditsEntry sCreditsEntry_MusicComposition = {0, TRUE, sCreditsText_MusicComposition};
static const struct CreditsEntry sCreditsEntry_GoIchinose = {0, FALSE, sCreditsText_GoIchinose};
static const struct CreditsEntry sCreditsEntry_MorikazuAoki = {0, FALSE, sCreditsText_MorikazuAoki};
static const struct CreditsEntry sCreditsEntry_HitomiSato = {0, FALSE, sCreditsText_HitomiSato};
static const struct CreditsEntry sCreditsEntry_SoundEffectsPOKeMONVoices = {0, TRUE, sCreditsText_SoundEffectsPOKeMONVoices};
static const struct CreditsEntry sCreditsEntry_GameDesigners = {0, TRUE, sCreditsText_GameDesigners};
static const struct CreditsEntry sCreditsEntry_TeruyukiShimoyamada = {0, FALSE, sCreditsText_TeruyukiShimoyamada};
static const struct CreditsEntry sCreditsEntry_TakeshiKawachimaru = {0, FALSE, sCreditsText_TakeshiKawachimaru};
static const struct CreditsEntry sCreditsEntry_AkihitoTomisawa = {0, FALSE, sCreditsText_AkihitoTomisawa};
static const struct CreditsEntry sCreditsEntry_SuguruNakatsui = {0, FALSE, sCreditsText_SuguruNakatsui};
static const struct CreditsEntry sCreditsEntry_TetsujiOhta = {0, FALSE, sCreditsText_TetsujiOhta};
static const struct CreditsEntry sCreditsEntry_KenjiMatsushima = {0, FALSE, sCreditsText_KenjiMatsushima};
static const struct CreditsEntry sCreditsEntry_KojiNishino = {0, FALSE, sCreditsText_KojiNishino};
static const struct CreditsEntry sCreditsEntry_ShigeruOhmori = {0, FALSE, sCreditsText_ShigeruOhmori};
static const struct CreditsEntry sCreditsEntry_TadashiTakahashi = {0, FALSE, sCreditsText_TadashiTakahashi};
static const struct CreditsEntry sCreditsEntry_ScenarioPlot = {0, TRUE, sCreditsText_ScenarioPlot};
static const struct CreditsEntry sCreditsEntry_Scenario = {0, TRUE, sCreditsText_Scenario};
static const struct CreditsEntry sCreditsEntry_ToshinobuMatsumiya = {0, FALSE, sCreditsText_ToshinobuMatsumiya};
static const struct CreditsEntry sCreditsEntry_ScriptDesigners = {0, TRUE, sCreditsText_ScriptDesigners};
static const struct CreditsEntry sCreditsEntry_MapDesigners = {0, TRUE, sCreditsText_MapDesigners};
static const struct CreditsEntry sCreditsEntry_POKeMONDesigners = {0, TRUE, sCreditsText_POKeMONDesigners};
static const struct CreditsEntry sCreditsEntry_AtsukoNishida = {0, FALSE, sCreditsText_AtsukoNishida};
static const struct CreditsEntry sCreditsEntry_MuneoSaito = {0, FALSE, sCreditsText_MuneoSaito};
static const struct CreditsEntry sCreditsEntry_RenaYoshikawa = {0, FALSE, sCreditsText_RenaYoshikawa};
static const struct CreditsEntry sCreditsEntry_JunOkutani = {0, FALSE, sCreditsText_JunOkutani};
static const struct CreditsEntry sCreditsEntry_Producers = {0, TRUE, sCreditsText_Producers};
static const struct CreditsEntry sCreditsEntry_HiroyukiJinnai = {0, FALSE, sCreditsText_HiroyukiJinnai};
static const struct CreditsEntry sCreditsEntry_HitoshiYamagami = {0, FALSE, sCreditsText_HitoshiYamagami};
static const struct CreditsEntry sCreditsEntry_GakujiNomoto = {0, FALSE, sCreditsText_GakujiNomoto};
static const struct CreditsEntry sCreditsEntry_HiroakiTsuru = {0, FALSE, sCreditsText_HiroakiTsuru};
static const struct CreditsEntry sCreditsEntry_ExecutiveDirector = {0, TRUE, sCreditsText_ExecutiveDirector};
static const struct CreditsEntry sCreditsEntry_SatoshiTajiri = {0, FALSE, sCreditsText_SatoshiTajiri};
static const struct CreditsEntry sCreditsEntry_ExecutiveProducers = {0, TRUE, sCreditsText_ExecutiveProducers};
static const struct CreditsEntry sCreditsEntry_SatoruIwata = {0, FALSE, sCreditsText_SatoruIwata};
static const struct CreditsEntry sCreditsEntry_TsunekazIshihara = {0, FALSE, sCreditsText_TsunekazIshihara};
static const struct CreditsEntry sCreditsEntry_SpecialThanks = {0, TRUE, sCreditsText_SpecialThanks};
static const struct CreditsEntry sCreditsEntry_ToTheRomHackingCommunity = {0, FALSE, sCreditsText_ToTheRomHackingCommunity};
static const struct CreditsEntry sCreditsEntry_AndToEveryoneWhoPlaysHaluna = {0, FALSE, sCreditsText_AndToEveryoneWhoPlaysHaluna};
static const struct CreditsEntry sCreditsEntry_HalunaIsAFreeFanProject = {0, TRUE, sCreditsText_HalunaIsAFreeFanProject};
static const struct CreditsEntry sCreditsEntry_POKeMONBelongsToNintendo = {0, FALSE, sCreditsText_POKeMONBelongsToNintendo};
static const struct CreditsEntry sCreditsEntry_CreaturesIncAndGAMEFREAK = {0, FALSE, sCreditsText_CreaturesIncAndGAMEFREAK};
static const struct CreditsEntry sCreditsEntry_ThankYouForPlayingPLAYER = {0, TRUE, sCreditsText_ThankYouForPlayingPLAYER};
static const struct CreditsEntry sCreditsEntry_YourJourneyGoesOn = {0, FALSE, sCreditsText_YourJourneyGoesOn};
static const struct CreditsEntry sCreditsEntry_HalunaStillHasSecretsToFind = {0, FALSE, sCreditsText_HalunaStillHasSecretsToFind};

#define _ &sCreditsEntry_EmptyString
static const struct CreditsEntry *const sCreditsEntryPointerTable[PAGE_COUNT][ENTRIES_PER_PAGE] =
{
    [PAGE_TITLE] = {
        _,
        &sCreditsEntry_POKeMONLEGENDSHALUNA,
        &sCreditsEntry_Credits,
        _,
        _,
    },
    [PAGE_GAME_BY] = {
        _,
        &sCreditsEntry_AGameBy,
        &sCreditsEntry_Wargun,
        _,
        _,
    },
    [PAGE_STORY] = {
        _,
        &sCreditsEntry_StoryAndWorld,
        &sCreditsEntry_Wargun,
        _,
        _,
    },
    [PAGE_GRAPHICS] = {
        _,
        &sCreditsEntry_GraphicsAndHalunaPOKeMON,
        &sCreditsEntry_Wargun,
        _,
        _,
    },
    [PAGE_MUSIC] = {
        _,
        &sCreditsEntry_HalunaMusic,
        &sCreditsEntry_Wargun,
        _,
        _,
    },
    [PAGE_TEXTS] = {
        _,
        &sCreditsEntry_EnglishAndGermanTexts,
        &sCreditsEntry_Wargun,
        _,
        _,
    },
    [PAGE_ISLANDS_1] = {
        &sCreditsEntry_TheHalunaArchipelago,
        &sCreditsEntry_Shellcove,
        &sCreditsEntry_Palmgrove,
        &sCreditsEntry_Ashvale,
        &sCreditsEntry_ThermalCity,
    },
    [PAGE_ISLANDS_2] = {
        &sCreditsEntry_TheHalunaArchipelago,
        &sCreditsEntry_Falltop,
        &sCreditsEntry_Vineville,
        &sCreditsEntry_DunePost,
        &sCreditsEntry_Starhaven,
    },
    [PAGE_ISLANDS_3] = {
        &sCreditsEntry_TheHalunaArchipelago,
        &sCreditsEntry_Pearlton,
        &sCreditsEntry_SkyPath,
        &sCreditsEntry_SummitLeague,
        _,
    },
    [PAGE_ISLANDS_4] = {
        &sCreditsEntry_TheHalunaArchipelago,
        &sCreditsEntry_EmberCrater,
        &sCreditsEntry_JungleRuins,
        &sCreditsEntry_SaltCave,
        &sCreditsEntry_MoonGrotto,
    },
    [PAGE_CAST_1] = {
        _,
        &sCreditsEntry_TheNewCHAMPION,
        &sCreditsEntry_PLAYER,
        _,
        _,
    },
    [PAGE_CAST_2] = {
        _,
        &sCreditsEntry_FriendsFromShellcove,
        &sCreditsEntry_Jonah,
        &sCreditsEntry_ProfessorMarino,
        _,
    },
    [PAGE_CAST_3] = {
        &sCreditsEntry_KingsAndQueensOfTheIslands,
        &sCreditsEntry_Koralia,
        &sCreditsEntry_Sandro,
        &sCreditsEntry_Helios,
        &sCreditsEntry_Falko,
    },
    [PAGE_CAST_4] = {
        &sCreditsEntry_KingsAndQueensOfTheIslands,
        &sCreditsEntry_Flora,
        &sCreditsEntry_Rocco,
        &sCreditsEntry_Selene,
        &sCreditsEntry_Perla,
    },
    [PAGE_CAST_5] = {
        &sCreditsEntry_ELITEFOUR,
        &sCreditsEntry_Nox,
        &sCreditsEntry_Mara,
        &sCreditsEntry_Borea,
        &sCreditsEntry_Draco,
    },
    [PAGE_CAST_6] = {
        _,
        &sCreditsEntry_CHAMPIONOfTheSummitLeague,
        &sCreditsEntry_Aurelia,
        _,
        _,
    },
    [PAGE_CAST_7] = {
        _,
        &sCreditsEntry_TeamEbb,
        &sCreditsEntry_CaptainGraywhale,
        &sCreditsEntry_Marina,
        _,
    },
    [PAGE_CAST_8] = {
        &sCreditsEntry_PeopleOfTheIslands,
        &sCreditsEntry_Liana,
        &sCreditsEntry_Leilani,
        &sCreditsEntry_Keanu,
        &sCreditsEntry_Kai,
    },
    [PAGE_STARTERS] = {
        &sCreditsEntry_FirstPartnersFromHaluna,
        &sCreditsEntry_Kokolu,
        &sCreditsEntry_Funkini,
        &sCreditsEntry_Muschli,
        _,
    },
    [PAGE_HALUNA_MONS] = {
        _,
        &sCreditsEntry_NewInThePOKeDEX,
        &sCreditsEntry_87HalunaPOKeMON,
        _,
        _,
    },
    [PAGE_ENGINE] = {
        _,
        &sCreditsEntry_GameEngine,
        &sCreditsEntry_PokeemeraldExpansion,
        &sCreditsEntry_RHHRomHackingHideout,
        _,
    },
    [PAGE_DECOMP] = {
        _,
        &sCreditsEntry_DecompilationOfTheOriginal,
        &sCreditsEntry_Pokeemerald,
        &sCreditsEntry_Pret,
        _,
    },
    [PAGE_ENGINE_TEAM_1] = {
        &sCreditsEntry_PokeemeraldExpansionTeam,
        &sCreditsEntry_AgustinGDLV,
        &sCreditsEntry_Alex,
        &sCreditsEntry_Bassoonian,
        &sCreditsEntry_DizzyEggg,
    },
    [PAGE_ENGINE_TEAM_2] = {
        &sCreditsEntry_PokeemeraldExpansionTeam,
        &sCreditsEntry_Ghoulslash,
        &sCreditsEntry_Hedara90,
        &sCreditsEntry_MartinGriffin,
        &sCreditsEntry_Pawkkie,
    },
    [PAGE_ENGINE_TEAM_3] = {
        &sCreditsEntry_PokeemeraldExpansionTeam,
        &sCreditsEntry_PhilippAUER,
        &sCreditsEntry_Tertu,
        &sCreditsEntry_Psf,
        &sCreditsEntry_AndAllContributors,
    },
    [PAGE_ORIGINAL] = {
        _,
        &sCreditsEntry_BasedOn,
        &sCreditsEntry_POKeMONEMERALDVERSION,
        &sCreditsEntry_ByGAMEFREAK,
        _,
    },
    [PAGE_DIRECTOR] = {
        _,
        &sCreditsEntry_Director,
        &sCreditsEntry_ShigekiMorimoto,
        _,
        _,
    },
    [PAGE_ART_DIRECTOR] = {
        _,
        &sCreditsEntry_ArtDirector,
        &sCreditsEntry_KenSugimori,
        _,
        _,
    },
    [PAGE_WORLD_DIRECTOR] = {
        _,
        &sCreditsEntry_WorldDirector,
        &sCreditsEntry_JunichiMasuda,
        _,
        _,
    },
    [PAGE_LEAD_PROGRAMMER] = {
        &sCreditsEntry_LeadProgrammer,
        &sCreditsEntry_HisashiSogabe,
        &sCreditsEntry_LeadGraphicArtist,
        &sCreditsEntry_MotofumiFujiwara,
        _,
    },
    [PAGE_PROGRAMMERS_1] = {
        &sCreditsEntry_Programmers,
        &sCreditsEntry_HisashiSogabe,
        &sCreditsEntry_TomomichiOhta,
        &sCreditsEntry_NozomuSaito,
        _,
    },
    [PAGE_PROGRAMMERS_2] = {
        &sCreditsEntry_Programmers,
        &sCreditsEntry_AkitoMori,
        &sCreditsEntry_HiroyukiNakamura,
        &sCreditsEntry_MasaoTaya,
        _,
    },
    [PAGE_PROGRAMMERS_3] = {
        &sCreditsEntry_Programmers,
        &sCreditsEntry_SatoshiNohara,
        &sCreditsEntry_MiyukiIwasawa,
        &sCreditsEntry_YoshinoriMatsuda,
        &sCreditsEntry_KeitaKagaya,
    },
    [PAGE_PROGRAMMERS_4] = {
        &sCreditsEntry_Programmers,
        &sCreditsEntry_TetsuyaWatanabe,
        &sCreditsEntry_SosukeTamada,
        &sCreditsEntry_TakenoriOhta,
        _,
    },
    [PAGE_GRAPHIC_DESIGNERS_1] = {
        _,
        &sCreditsEntry_GraphicDesigners,
        &sCreditsEntry_MotofumiFujiwara,
        &sCreditsEntry_SatoshiOhta,
        _,
    },
    [PAGE_GRAPHIC_DESIGNERS_2] = {
        &sCreditsEntry_GraphicDesigners,
        &sCreditsEntry_KenkichiToyama,
        &sCreditsEntry_AsukaIwashita,
        &sCreditsEntry_TakaoUnno,
        _,
    },
    [PAGE_GRAPHIC_DESIGNERS_3] = {
        &sCreditsEntry_GraphicDesigners,
        &sCreditsEntry_KenSugimori,
        &sCreditsEntry_HironobuYoshida,
        &sCreditsEntry_AimiTomita,
        &sCreditsEntry_KanakoEo,
    },
    [PAGE_MUSIC_COMPOSITION] = {
        &sCreditsEntry_MusicComposition,
        &sCreditsEntry_GoIchinose,
        &sCreditsEntry_JunichiMasuda,
        &sCreditsEntry_MorikazuAoki,
        &sCreditsEntry_HitomiSato,
    },
    [PAGE_SOUND_EFFECTS] = {
        _,
        &sCreditsEntry_SoundEffectsPOKeMONVoices,
        &sCreditsEntry_GoIchinose,
        &sCreditsEntry_MorikazuAoki,
        _,
    },
    [PAGE_GAME_DESIGNERS_1] = {
        &sCreditsEntry_GameDesigners,
        &sCreditsEntry_ShigekiMorimoto,
        &sCreditsEntry_TeruyukiShimoyamada,
        &sCreditsEntry_TakeshiKawachimaru,
        &sCreditsEntry_AkihitoTomisawa,
    },
    [PAGE_GAME_DESIGNERS_2] = {
        &sCreditsEntry_GameDesigners,
        &sCreditsEntry_SuguruNakatsui,
        &sCreditsEntry_TetsujiOhta,
        &sCreditsEntry_HitomiSato,
        &sCreditsEntry_KenjiMatsushima,
    },
    [PAGE_GAME_DESIGNERS_3] = {
        &sCreditsEntry_GameDesigners,
        &sCreditsEntry_JunichiMasuda,
        &sCreditsEntry_KojiNishino,
        &sCreditsEntry_ShigeruOhmori,
        &sCreditsEntry_TadashiTakahashi,
    },
    [PAGE_SCENARIO_PLOT] = {
        &sCreditsEntry_ScenarioPlot,
        &sCreditsEntry_AkihitoTomisawa,
        &sCreditsEntry_JunichiMasuda,
        &sCreditsEntry_KojiNishino,
        _,
    },
    [PAGE_SCENARIO] = {
        &sCreditsEntry_Scenario,
        &sCreditsEntry_AkihitoTomisawa,
        &sCreditsEntry_HitomiSato,
        &sCreditsEntry_ToshinobuMatsumiya,
        _,
    },
    [PAGE_SCRIPT_DESIGNERS] = {
        &sCreditsEntry_ScriptDesigners,
        &sCreditsEntry_TomomichiOhta,
        &sCreditsEntry_SatoshiNohara,
        _,
        _,
    },
    [PAGE_MAP_DESIGNERS] = {
        &sCreditsEntry_MapDesigners,
        &sCreditsEntry_SuguruNakatsui,
        &sCreditsEntry_TeruyukiShimoyamada,
        &sCreditsEntry_ShigeruOhmori,
        &sCreditsEntry_TetsujiOhta,
    },
    [PAGE_PKMN_DESIGNERS_1] = {
        &sCreditsEntry_POKeMONDesigners,
        &sCreditsEntry_KenSugimori,
        &sCreditsEntry_MotofumiFujiwara,
        &sCreditsEntry_ShigekiMorimoto,
        _,
    },
    [PAGE_PKMN_DESIGNERS_2] = {
        &sCreditsEntry_POKeMONDesigners,
        &sCreditsEntry_HironobuYoshida,
        &sCreditsEntry_SatoshiOhta,
        &sCreditsEntry_AsukaIwashita,
        _,
    },
    [PAGE_PKMN_DESIGNERS_3] = {
        &sCreditsEntry_POKeMONDesigners,
        &sCreditsEntry_TakaoUnno,
        &sCreditsEntry_KanakoEo,
        &sCreditsEntry_AimiTomita,
        _,
    },
    [PAGE_PKMN_DESIGNERS_4] = {
        &sCreditsEntry_POKeMONDesigners,
        &sCreditsEntry_AtsukoNishida,
        &sCreditsEntry_MuneoSaito,
        &sCreditsEntry_RenaYoshikawa,
        &sCreditsEntry_JunOkutani,
    },
    [PAGE_PRODUCERS] = {
        &sCreditsEntry_Producers,
        &sCreditsEntry_HiroyukiJinnai,
        &sCreditsEntry_HitoshiYamagami,
        &sCreditsEntry_GakujiNomoto,
        &sCreditsEntry_HiroakiTsuru,
    },
    [PAGE_EXECUTIVE_DIRECTOR] = {
        _,
        &sCreditsEntry_ExecutiveDirector,
        &sCreditsEntry_SatoshiTajiri,
        _,
        _,
    },
    [PAGE_EXECUTIVE_PRODUCERS_1] = {
        _,
        &sCreditsEntry_ExecutiveProducers,
        &sCreditsEntry_SatoruIwata,
        _,
        _,
    },
    [PAGE_EXECUTIVE_PRODUCERS_2] = {
        _,
        &sCreditsEntry_ExecutiveProducers,
        &sCreditsEntry_TsunekazIshihara,
        _,
        _,
    },
    [PAGE_THANKS] = {
        _,
        &sCreditsEntry_SpecialThanks,
        &sCreditsEntry_ToTheRomHackingCommunity,
        &sCreditsEntry_AndToEveryoneWhoPlaysHaluna,
        _,
    },
    [PAGE_DISCLAIMER] = {
        _,
        &sCreditsEntry_HalunaIsAFreeFanProject,
        &sCreditsEntry_POKeMONBelongsToNintendo,
        &sCreditsEntry_CreaturesIncAndGAMEFREAK,
        _,
    },
    [PAGE_GOODBYE] = {
        _,
        &sCreditsEntry_ThankYouForPlayingPLAYER,
        &sCreditsEntry_YourJourneyGoesOn,
        &sCreditsEntry_HalunaStillHasSecretsToFind,
        _,
    },
};
#undef _
