#ifndef GUARD_CONSTANTS_HALUNA_PAD_H
#define GUARD_CONSTANTS_HALUNA_PAD_H

// Pokemon Legenden Haluna: ride Pokemon of the ISLAND PAD (they replace the HMs).
#define HALUNA_RIDE_DONPHAN    0   // smashes cracked boulders (Rock Smash)
#define HALUNA_RIDE_WAILORD    1   // carries you over the sea (Surf)
#define HALUNA_RIDE_SALAMENCE  2   // flies you to visited places (Fly)
#define HALUNA_RIDE_HARIYAMA   3   // pushes heavy boulders (Strength)
#define HALUNA_RIDE_GYARADOS   4   // climbs waterfalls (Waterfall)
#define HALUNA_RIDE_RELICANTH  5   // dives into deep water (Dive)
#define HALUNA_RIDE_MIGHTYENA  6   // sniffs out hidden items
#define HALUNA_RIDE_RAYQUAZA   7   // carries you above the clouds and back
#define HALUNA_RIDE_COUNT      8

// "Party slot" a field move script gets back from checkfieldmove when a ride Pokemon does the job.
// bufferpartymonnick and the field move cut-in understand it.
#define HALUNA_RIDE_SLOT       7

#endif // GUARD_CONSTANTS_HALUNA_PAD_H
