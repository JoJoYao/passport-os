#pragma once

#include "radio_player.h"

#include <cstddef>

struct RadioLocation {
    char country_code[4];
    char region[48];
    char city[48];
    char search_city[48];
};

using RadioCatalogCancelled = bool (*)();

// Locates the radio from its public network address and loads playable MP3
// stations for the detected Taiwan county/city. Non-Taiwan IP/profile results
// fall back to Taipei; sparse results fall back to the Taiwan region.
std::size_t radio_catalog_discover(RadioStation *stations, std::size_t capacity,
                                   RadioLocation *location,
                                   RadioCatalogCancelled cancelled = nullptr);

// True for one of Taiwan's 22 counties/cities (full/short name, 馬祖 alias,
// English alias) or a Taiwan region; used to validate voice requests.
bool radio_catalog_known_place(const char *name);

// True when a station name contains the spoken station query, accepting
// Traditional/Simplified spelling differences.
bool radio_catalog_station_matches(const char *station_name, const char *query);

// Searches playable Taiwan stations (countrycode=TW) by station name without
// requiring a city.
std::size_t radio_catalog_search_station(const char *query, RadioStation *stations,
                                         std::size_t capacity, RadioLocation *location,
                                         RadioCatalogCancelled cancelled = nullptr);

// Loads the most popular playable stations for a Taiwan county/city.
// This skips IP geolocation and is used by the on-device city selector.
std::size_t radio_catalog_discover_city(const char *city, RadioStation *stations,
                                        std::size_t capacity,
                                        RadioLocation *location);

// Preferred profile location skips IP geolocation; empty city uses IP instead.
// Sparse local results are topped up with Taiwan-region results. Voice
// requests may pass station keywords (including "" for any local station) to
// stop directory lookups once that station is found.
std::size_t radio_catalog_discover_location(const RadioLocation &preferred,
                                           RadioStation *stations, std::size_t capacity,
                                           RadioLocation *location,
                                           RadioCatalogCancelled cancelled = nullptr,
                                           const char *voice_station = nullptr);
