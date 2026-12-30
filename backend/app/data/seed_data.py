"""
Bogata baza startowa (Seed Data) dla platformy CineWave (hybryda Filmweb + Netflix).
Zawiera 14 rozpoznawalnych filmów i seriali wraz z recenzjami społeczności.
Autor warstwy API: Piotr Misiak (127054)
"""

from typing import Any


INITIAL_WATCHLIST_IDS: list[str] = [
    "diuna-czesc-druga",
    "1670",
    "interstellar",
    "cyberpunk-edgerunners",
]


def get_initial_productions() -> list[dict[str, Any]]:
    """Zwraca początkową kolekcję produkcji filmowych i serialowych."""
    return [
        {
            "id": "diuna-czesc-druga",
            "slug": "diuna-czesc-druga",
            "title": "Diuna: Część druga",
            "original_title": "Dune: Part Two",
            "media_type": "movie",
            "year": 2024,
            "director": "Denis Villeneuve",
            "duration": "2 godz. 46 min",
            "country": "USA / Kanada",
            "age_rating": "13+",
            "genres": ["Sci-Fi", "Dramat", "Przygodowy"],
            "description": (
                "Paul Atryda łączy siły z Chani oraz Fremenami na pustynnej planecie Arrakis, "
                "wkraczając na wojenną ścieżkę zemsty przeciwko spiskowcom, którzy zniszczyli jego ród. "
                "Stając przed wyborem między miłością życia a losem znanego wszechświata, musi zapobiec "
                "straszliwej przyszłości, którą tylko on potrafi przewidzieć."
            ),
            "cast": ["Timothée Chalamet", "Zendaya", "Rebecca Ferguson", "Javier Bardem", "Austin Butler"],
            "poster_url": "assets/posters/diuna-czesc-druga.svg",
            "backdrop_accent": "#f59e0b",
            "base_rating": 8.8,
            "base_votes": 14,
            "featured": True,
            "trailer_quote": "Niech żyją wojownicy pustyni. Kto kontroluje przyprawę, kontroluje wszechświat.",
            "created_at": "2026-12-01T18:00:00Z",
            "created_by_user_id": None,
            "is_verified": True,
            "reviews": [
                {
                    "id": "rev-dune-1",
                    "production_id": "diuna-czesc-druga",
                    "author": "Marek_KinoManiak",
                    "rating": 10,
                    "headline": "Monumentalne kino sci-fi naszych czasów!",
                    "comment": (
                        "Villeneuve stworzył współczesne Gwiezdne Wojny dla dorosłego widza. "
                        "Scena jazdy na czerwiu pustyni z muzyką Hansa Zimmera przechodzi do historii kina."
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-10T20:15:00Z",
                    "likes_count": 24,
                    "user_id": None,
                    "is_approved": True,
                },
                {
                    "id": "rev-dune-2",
                    "production_id": "diuna-czesc-druga",
                    "author": "Karolina_W",
                    "rating": 9,
                    "headline": "Wizualna uczta i świetna przemiana Paula",
                    "comment": (
                        "Zdjęcia Greiga Frasera na Giedi Prime w czerni i bieli robią piorunujące wrażenie. "
                        "Chalamet w drugiej połowie filmu absolutnie kradnie ekran."
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-14T19:40:00Z",
                    "likes_count": 15,
                    "user_id": None,
                    "is_approved": True,
                },
            ],
        },
        {
            "id": "1670",
            "slug": "1670",
            "title": "1670",
            "original_title": "1670",
            "media_type": "series",
            "year": 2023,
            "director": "Maciej Buchwald, Kordian Kądziela",
            "duration": "2 sezony (16 odc.)",
            "country": "Polska",
            "age_rating": "16+",
            "genres": ["Komedia", "Historyczny"],
            "description": (
                "Rok 1670. Jan Paweł Adamczewski, właściciel (mniejszej) połowy wsi Adamczycha, "
                "marzy o tym, by zapisać się na kartach historii jako najsłynniejszy Jan Paweł w dziejach Polski. "
                "Na drodze stają mu jednak kłótliwy sąsiad Andrzej, zbuntowane dzieci oraz trudy sarmackiej codzienności."
            ),
            "cast": ["Bartłomiej Topa", "Katarzyna Herman", "Martyna Byczkowska", "Michał Sikorski", "Michał Balicki"],
            "poster_url": "assets/posters/1670.svg",
            "backdrop_accent": "#eab308",
            "base_rating": 8.6,
            "base_votes": 16,
            "featured": True,
            "trailer_quote": "Hop, hop, hop! Rzeczpospolita Szlachecka w krzywym zwierciadle mockumentu.",
            "created_at": "2026-12-02T12:00:00Z",
            "created_by_user_id": None,
            "is_verified": True,
            "reviews": [
                {
                    "id": "rev-1670-1",
                    "production_id": "1670",
                    "author": "Sarmata_z_Adamczychy",
                    "rating": 9,
                    "headline": "Polskie The Office w XVII wieku — złoto!",
                    "comment": (
                        "Bartłomiej Topa jako Jan Paweł to rola życia. Każdy odcinek sypie cytatami, "
                        "które od razu wchodzą do codziennego języka, a scenografia błota i dworku jest bezbłędna."
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-11T17:20:00Z",
                    "likes_count": 31,
                    "user_id": None,
                    "is_approved": True,
                },
                {
                    "id": "rev-1670-2",
                    "production_id": "1670",
                    "author": "Ania_Recenzuje",
                    "rating": 8,
                    "headline": "Błyskotliwa satyra na nasze przywary",
                    "comment": (
                        "Świetne połączenie humoru absurdalnego z komentarzem społecznym. "
                        "Ksiądz Jakub i Aniela to moje ulubione postacie drugoplanowe!"
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-18T21:05:00Z",
                    "likes_count": 12,
                    "user_id": None,
                    "is_approved": True,
                },
            ],
        },
        {
            "id": "cyberpunk-edgerunners",
            "slug": "cyberpunk-edgerunners",
            "title": "Cyberpunk: Edgerunners",
            "original_title": "Cyberpunk: Edgerunners",
            "media_type": "series",
            "year": 2022,
            "director": "Hiroyuki Imaishi (CD Projekt RED / Trigger)",
            "duration": "1 sezon (10 odc.)",
            "country": "Polska / Japonia",
            "age_rating": "18+",
            "genres": ["Animacja", "Sci-Fi", "Akcja"],
            "description": (
                "Chłopak z ulicy próbuje przetrwać w zdominowanym przez technologię i modyfikacje ciała "
                "mieście przyszłości — Night City. Mając wszystko do stracenia, postanawia zostać edgerunnerem: "
                "wyjętym spod prawa najemnikiem znanym również jako cyberpunk."
            ),
            "cast": ["Aoi Yuuki", "KENN", "Hiroki Touchi", "Michiko Kaiden", "Giancarlo Esposito"],
            "poster_url": "assets/posters/cyberpunk-edgerunners.svg",
            "backdrop_accent": "#facc15",
            "base_rating": 8.7,
            "base_votes": 13,
            "featured": True,
            "trailer_quote": "W Night City nie zapamiętują cię za to, jak żyłeś, tylko za to, jak zginąłeś.",
            "created_at": "2026-12-03T15:30:00Z",
            "created_by_user_id": None,
            "is_verified": True,
            "reviews": [
                {
                    "id": "rev-cp-1",
                    "production_id": "cyberpunk-edgerunners",
                    "author": "NightCityRunner",
                    "rating": 10,
                    "headline": "I Really Want to Stay at Your House już nigdy nie brzmi tak samo",
                    "comment": (
                        "Studio Trigger i polski CD Projekt RED dowieźli emocjonalny walec. "
                        "10 odcinków bez ani minuty dłużyzny, obłędna neonowa kreska i finał na Księżycu, po którym trudno się pozbierać."
                    ),
                    "has_spoiler": True,
                    "created_at": "2026-12-12T23:10:00Z",
                    "likes_count": 29,
                    "user_id": None,
                    "is_approved": True,
                },
                {
                    "id": "rev-cp-2",
                    "production_id": "cyberpunk-edgerunners",
                    "author": "Piotrek_Dev",
                    "rating": 9,
                    "headline": "Wzorowa adaptacja uniwersum gry",
                    "comment": (
                        "Dźwięki interfejsu, lokacje żywcem wyjęte z Night City i genialny soundtrack z Dawidem Podsiadło w czołówce."
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-19T14:45:00Z",
                    "likes_count": 18,
                    "user_id": None,
                    "is_approved": True,
                },
            ],
        },
        {
            "id": "skazani-na-shawshank",
            "slug": "skazani-na-shawshank",
            "title": "Skazani na Shawshank",
            "original_title": "The Shawshank Redemption",
            "media_type": "movie",
            "year": 1994,
            "director": "Frank Darabont",
            "duration": "2 godz. 22 min",
            "country": "USA",
            "age_rating": "16+",
            "genres": ["Dramat"],
            "description": (
                "Adaptacja opowiadania Stephena Kinga. Niesłusznie skazany na podwójne dożywocie bankier "
                "Andy Dufresne trafia do surowego więzienia Shawshank, gdzie nawiązuje niezwykłą przyjaźń z Redem "
                "i udowadnia, że nadzieja jest rzeczą, której nie da się zamknąć za kratami."
            ),
            "cast": ["Tim Robbins", "Morgan Freeman", "Bob Gunton", "William Sadler", "Clancy Brown"],
            "poster_url": "assets/posters/skazani-na-shawshank.svg",
            "backdrop_accent": "#38bdf8",
            "base_rating": 9.2,
            "base_votes": 18,
            "featured": False,
            "trailer_quote": "Strach trzyma cię w niewoli. Nadzieja daje ci wolność.",
            "created_at": "2026-12-01T10:00:00Z",
            "created_by_user_id": None,
            "is_verified": True,
            "reviews": [
                {
                    "id": "rev-shaw-1",
                    "production_id": "skazani-na-shawshank",
                    "author": "KlasykFilmwebu",
                    "rating": 10,
                    "headline": "Nie bez powodu numer 1 światowych rankingów",
                    "comment": (
                        "Film kompletny. Narracja Morgana Freemana działa jak balsam, a zakończenie za każdym razem "
                        "wywołuje ciarki niezależnie od tego, który raz się go ogląda."
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-05T18:30:00Z",
                    "likes_count": 42,
                    "user_id": None,
                    "is_approved": True,
                }
            ],
        },
        {
            "id": "breaking-bad",
            "slug": "breaking-bad",
            "title": "Breaking Bad",
            "original_title": "Breaking Bad",
            "media_type": "series",
            "year": 2008,
            "director": "Vince Gilligan",
            "duration": "5 sezonów (62 odc.)",
            "country": "USA",
            "age_rating": "18+",
            "genres": ["Kryminał", "Dramat", "Thriller"],
            "description": (
                "Gdy u spokojnego nauczyciela chemii z Albuquerque, Waltera White'a, lekarze diagnozują "
                "nieoperacyjnego raka płuc, mężczyzna postanawia zabezpieczyć finansowo swoją rodzinę. "
                "Wraz z dawnym uczniem Jessem Pinkmanem zaczyna produkować najczystszą metamfetaminę na rynku."
            ),
            "cast": ["Bryan Cranston", "Aaron Paul", "Anna Gunn", "Giancarlo Esposito", "Bob Odenkirk"],
            "poster_url": "assets/posters/breaking-bad.svg",
            "backdrop_accent": "#22c55e",
            "base_rating": 9.3,
            "base_votes": 17,
            "featured": False,
            "trailer_quote": "I am not in danger, Skyler. I am the danger.",
            "created_at": "2026-12-01T11:00:00Z",
            "created_by_user_id": None,
            "is_verified": True,
            "reviews": [
                {
                    "id": "rev-bb-1",
                    "production_id": "breaking-bad",
                    "author": "Heisenberg_PL",
                    "rating": 10,
                    "headline": "Najlepszy łuk przemiany bohatera w historii telewizji",
                    "comment": (
                        "Z sezonu na sezon napięcie tylko rośnie, aż do legendarnego odcinka Ozymandias. "
                        "Cranston i Aaron Paul stworzyli duet nie do podrobienia."
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-07T22:00:00Z",
                    "likes_count": 37,
                    "user_id": None,
                    "is_approved": True,
                }
            ],
        },
        {
            "id": "oppenheimer",
            "slug": "oppenheimer",
            "title": "Oppenheimer",
            "original_title": "Oppenheimer",
            "media_type": "movie",
            "year": 2023,
            "director": "Christopher Nolan",
            "duration": "3 godz. 00 min",
            "country": "USA / Wielka Brytania",
            "age_rating": "16+",
            "genres": ["Biograficzny", "Dramat", "Historyczny"],
            "description": (
                "Historia amerykańskiego fizyka teoretycznego J. Roberta Oppenheimera oraz jego roli "
                "w tajnym Projekcie Manhattan, który doprowadził do skonstruowania pierwszej bomby atomowej "
                "i na zawsze zmienił oblicze współczesnego świata."
            ),
            "cast": ["Cillian Murphy", "Emily Blunt", "Matt Damon", "Robert Downey Jr.", "Florence Pugh"],
            "poster_url": "assets/posters/oppenheimer.svg",
            "backdrop_accent": "#f97316",
            "base_rating": 8.5,
            "base_votes": 15,
            "featured": False,
            "trailer_quote": "Staliśmy się Śmiercią — niszczycielem światów.",
            "created_at": "2026-12-04T09:15:00Z",
            "created_by_user_id": None,
            "is_verified": True,
            "reviews": [
                {
                    "id": "rev-opp-1",
                    "production_id": "oppenheimer",
                    "author": "Tomasz_IMAX",
                    "rating": 9,
                    "headline": "Trzy godziny dialogów trzymające w napięciu jak thriller!",
                    "comment": (
                        "Próba Trinity i cisza poprzedzająca falę uderzeniową to mistrzostwo reżyserii dźwięku. "
                        "Zasłużone Oscary dla Cilliana Murphy'ego oraz Ludwiga Göranssona."
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-15T16:50:00Z",
                    "likes_count": 19,
                    "user_id": None,
                    "is_approved": True,
                }
            ],
        },
        {
            "id": "interstellar",
            "slug": "interstellar",
            "title": "Interstellar",
            "original_title": "Interstellar",
            "media_type": "movie",
            "year": 2014,
            "director": "Christopher Nolan",
            "duration": "2 godz. 49 min",
            "country": "USA / Wielka Brytania",
            "age_rating": "13+",
            "genres": ["Sci-Fi", "Dramat", "Przygodowy"],
            "description": (
                "Gdy czas ludzkości na Ziemi dobiega końca wskutek zmian klimatycznych, zespół badaczy "
                "pod wodzą byłego pilota NASA Coopera wyrusza przez nowo odkryty tunel czasoprzestrzenny "
                "w pobliżu Saturna, by znaleźć nowy dom dla ludzkości wśród gwiazd."
            ),
            "cast": ["Matthew McConaughey", "Anne Hathaway", "Jessica Chastain", "Michael Caine", "Matt Damon"],
            "poster_url": "assets/posters/interstellar.svg",
            "backdrop_accent": "#60a5fa",
            "base_rating": 8.9,
            "base_votes": 16,
            "featured": False,
            "trailer_quote": "Ludzkość narodziła się na Ziemi, ale nie było jej pisane tu umrzeć.",
            "created_at": "2026-12-04T12:00:00Z",
            "created_by_user_id": None,
            "is_verified": True,
            "reviews": [
                {
                    "id": "rev-inter-1",
                    "production_id": "interstellar",
                    "author": "AstroFizyk99",
                    "rating": 10,
                    "headline": "Organy Hansa Zimmera + Gargantua = czyste wzruszenie",
                    "comment": (
                        "Scena dokowania do wirującej stacji Endurance i odsłuchiwanie wiadomości z 23 lat "
                        "to jedne z najpotężniejszych momentów w kinie XXI wieku."
                    ),
                    "has_spoiler": True,
                    "created_at": "2026-12-13T21:15:00Z",
                    "likes_count": 33,
                    "user_id": None,
                    "is_approved": True,
                }
            ],
        },
        {
            "id": "czarnobyl",
            "slug": "czarnobyl",
            "title": "Czarnobyl",
            "original_title": "Chernobyl",
            "media_type": "series",
            "year": 2019,
            "director": "Johan Renck, Craig Mazin",
            "duration": "Miniserial (5 odc.)",
            "country": "USA / Wielka Brytania",
            "age_rating": "18+",
            "genres": ["Dramat", "Historyczny"],
            "description": (
                "Kwiecień 1986 roku. Po katastrofalnej eksplozji reaktora w Czarnobylskiej Elektrowni Jądrowej "
                "naukowcy Walerij Legasow i Ulana Chomiuk wraz z Borysem Szczerbiną walczą o ograniczenie "
                "skutków skażenia Europy oraz ujawnienie prawdy ukrywanej przez aparat państwowy."
            ),
            "cast": ["Jared Harris", "Stellan Skarsgård", "Emily Watson", "Paul Ritter", "Jessie Buckley"],
            "poster_url": "assets/posters/czarnobyl.svg",
            "backdrop_accent": "#14b8a6",
            "base_rating": 9.1,
            "base_votes": 15,
            "featured": False,
            "trailer_quote": "Jaka jest cena kłamstw? Nie mylimy ich z prawdą, lecz przestajemy prawdę rozpoznawać.",
            "created_at": "2026-12-05T10:30:00Z",
            "created_by_user_id": None,
            "is_verified": True,
            "reviews": [
                {
                    "id": "rev-cher-1",
                    "production_id": "czarnobyl",
                    "author": "Michal_K",
                    "rating": 10,
                    "headline": "Przerażająco realistyczny bardziej niż niejeden horror",
                    "comment": (
                        "Trzeszczenie licznika Geigera podczas oczyszczania dachu w czwartym odcinku wywołuje autentyczny lęk. "
                        "Perfekcyjny pięcioodcinkowy miniserial."
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-16T20:00:00Z",
                    "likes_count": 27,
                    "user_id": None,
                    "is_approved": True,
                }
            ],
        },
        {
            "id": "mroczny-rycerz",
            "slug": "mroczny-rycerz",
            "title": "Mroczny Rycerz",
            "original_title": "The Dark Knight",
            "media_type": "movie",
            "year": 2008,
            "director": "Christopher Nolan",
            "duration": "2 godz. 32 min",
            "country": "USA / Wielka Brytania",
            "age_rating": "13+",
            "genres": ["Akcja", "Kryminał", "Thriller"],
            "description": (
                "Batman, komisarz Jim Gordon i prokurator Harvey Dent zawierają sojusz, aby rozbić "
                "przestępcze podziemie Gotham City. Ich plany krzyżuje pojawienie się Jokera — "
                "genialnego anarchisty, który pogrąża miasto w moralnym chaosie."
            ),
            "cast": ["Christian Bale", "Heath Ledger", "Aaron Eckhart", "Gary Oldman", "Michael Caine"],
            "poster_url": "assets/posters/mroczny-rycerz.svg",
            "backdrop_accent": "#3b82f6",
            "base_rating": 9.0,
            "base_votes": 16,
            "featured": False,
            "trailer_quote": "Why so serious? Niektórzy ludzie chcą po prostu patrzeć, jak świat płonie.",
            "created_at": "2026-12-05T14:20:00Z",
            "created_by_user_id": None,
            "is_verified": True,
            "reviews": [
                {
                    "id": "rev-tdk-1",
                    "production_id": "mroczny-rycerz",
                    "author": "GothamWatcher",
                    "rating": 10,
                    "headline": "Heath Ledger jako Joker to absolutny panteon aktorstwa",
                    "comment": (
                        "To bardziej mroczny thriller kryminalny w stylu Gorączki Michaela Manna niż zwykły film superbohaterski."
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-17T19:00:00Z",
                    "likes_count": 26,
                    "user_id": None,
                    "is_approved": True,
                }
            ],
        },
        {
            "id": "dark",
            "slug": "dark",
            "title": "Dark",
            "original_title": "Dark",
            "media_type": "series",
            "year": 2017,
            "director": "Baran bo Odar, Jantje Friese",
            "duration": "3 sezony (26 odc.)",
            "country": "Niemcy",
            "age_rating": "16+",
            "genres": ["Sci-Fi", "Tajemnica", "Thriller"],
            "description": (
                "Zaginięcie dwojga dzieci w niemieckim miasteczku Winden położonym obok elektrowni atomowej "
                "odsłania mroczne sekrety czterech powiązanych ze sobą rodzin oraz zagadkę podróży w czasie "
                "obejmującą kilka pokoleń."
            ),
            "cast": ["Louis Hofmann", "Lisa Vicari", "Andreas Pietschmann", "Maja Schöne", "Oliver Masucci"],
            "poster_url": "assets/posters/dark.svg",
            "backdrop_accent": "#a855f7",
            "base_rating": 8.6,
            "base_votes": 14,
            "featured": False,
            "trailer_quote": "Początek jest końcem, a koniec jest początkiem. Wszystko jest ze sobą połączone.",
            "created_at": "2026-12-06T16:10:00Z",
            "created_by_user_id": None,
            "is_verified": True,
            "reviews": [
                {
                    "id": "rev-dark-1",
                    "production_id": "dark",
                    "author": "WindenTimeTraveler",
                    "rating": 9,
                    "headline": "Serial, do którego warto rozrysować drzewo genealogiczne",
                    "comment": (
                        "Najbardziej przemyślana układanka o podróżach w czasie w historii Netflixa. "
                        "Dobór aktorów grających te same postacie w różnym wieku to czysty geniusz castingu."
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-18T18:25:00Z",
                    "likes_count": 21,
                    "user_id": None,
                    "is_approved": True,
                }
            ],
        },
        {
            "id": "incepcja",
            "slug": "incepcja",
            "title": "Incepcja",
            "original_title": "Inception",
            "media_type": "movie",
            "year": 2010,
            "director": "Christopher Nolan",
            "duration": "2 godz. 28 min",
            "country": "USA / Wielka Brytania",
            "age_rating": "13+",
            "genres": ["Sci-Fi", "Thriller", "Akcja"],
            "description": (
                "Dom Cobb jest mistrzem wydobywania cennych sekretów ukrytych głęboko w podświadomości "
                "podczas fazy snu. Aby odzyskać dawne życie, podejmuje się zadania pozornie niemożliwego: "
                "zaszczepienia nowej idei w umyśle spadkobiercy potężnej korporacji."
            ),
            "cast": ["Leonardo DiCaprio", "Joseph Gordon-Levitt", "Elliot Page", "Tom Hardy", "Cillian Murphy"],
            "poster_url": "assets/posters/incepcja.svg",
            "backdrop_accent": "#ec4899",
            "base_rating": 8.7,
            "base_votes": 15,
            "featured": False,
            "trailer_quote": "Jaki jest najbardziej odporny pasożyt? Idea. Raz zasiana w umyśle, zostaje na zawsze.",
            "created_at": "2026-12-06T18:00:00Z",
            "created_by_user_id": None,
            "is_verified": True,
            "reviews": [
                {
                    "id": "rev-inc-1",
                    "production_id": "incepcja",
                    "author": "TotemSpinner",
                    "rating": 9,
                    "headline": "Walka w obracającym się korytarzu hotelowym wciąż zachwyca!",
                    "comment": (
                        "Praktyczne efekty specjalne starzeją się jak wino, a motyw przewodni 'Time' chwyta za serce przy każdym seansie."
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-20T15:10:00Z",
                    "likes_count": 20,
                    "user_id": None,
                    "is_approved": True,
                }
            ],
        },
        {
            "id": "arcane",
            "slug": "arcane",
            "title": "Arcane",
            "original_title": "Arcane",
            "media_type": "series",
            "year": 2021,
            "director": "Christian Linke, Alex Yee (Fortiche)",
            "duration": "2 sezony (18 odc.)",
            "country": "USA / Francja",
            "age_rating": "16+",
            "genres": ["Animacja", "Fantasy", "Akcja"],
            "description": (
                "Wśród narastającego konfliktu między bogatym, utopijnym miastem Piltover a mrocznym, "
                "uciskanym podziemiem Zaun dwie siostry — Vi oraz Jinx — stają po przeciwnych stronach "
                "barykady w wojnie napędzanej magiczną technologią Hextech."
            ),
            "cast": ["Hailee Steinfeld", "Ella Purnell", "Kevin Alejandro", "Katie Leung", "Reed Shannon"],
            "poster_url": "assets/posters/arcane.svg",
            "backdrop_accent": "#c084fc",
            "base_rating": 8.9,
            "base_votes": 14,
            "featured": False,
            "trailer_quote": "Każda klatka wygląda jak ręcznie malowany obraz olejny ożywiony na ekranie.",
            "created_at": "2026-12-07T13:45:00Z",
            "created_by_user_id": None,
            "is_verified": True,
            "reviews": [
                {
                    "id": "rev-arc-1",
                    "production_id": "arcane",
                    "author": "PiltoverArt",
                    "rating": 10,
                    "headline": "Nie musisz znać gry, żeby zakochać się w tej animacji",
                    "comment": (
                        "Francuskie studio Fortiche wyznaczyło zupełnie nowy standard animacji 3D łączonej z malarstwem 2D. "
                        "Relacja Vi i Powder łamie serce."
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-21T20:40:00Z",
                    "likes_count": 23,
                    "user_id": None,
                    "is_approved": True,
                }
            ],
        },
        {
            "id": "blade-runner-2049",
            "slug": "blade-runner-2049",
            "title": "Blade Runner 2049",
            "original_title": "Blade Runner 2049",
            "media_type": "movie",
            "year": 2017,
            "director": "Denis Villeneuve",
            "duration": "2 godz. 44 min",
            "country": "USA / Wielka Brytania / Kanada",
            "age_rating": "16+",
            "genres": ["Sci-Fi", "Kryminał", "Dramat"],
            "description": (
                "Trzydzieści lat po wydarzeniach z pierwszego filmu nowy łowca androidów, oficer K z policji "
                "Los Angeles, odkrywa głęboko skrywaną tajemnicę mogącą pogrążyć resztki społeczeństwa w chaosie. "
                "Śledztwo prowadzi go do zaginionego przed dekadami Ricka Deckarda."
            ),
            "cast": ["Ryan Gosling", "Harrison Ford", "Ana de Armas", "Sylvia Hoeks", "Robin Wright"],
            "poster_url": "assets/posters/blade-runner-2049.svg",
            "backdrop_accent": "#fb7185",
            "base_rating": 8.4,
            "base_votes": 13,
            "featured": False,
            "trailer_quote": "Umrzeć za słuszną sprawę to najbardziej ludzka rzecz, jaką możemy uczynić.",
            "created_at": "2026-12-08T17:00:00Z",
            "created_by_user_id": None,
            "is_verified": True,
            "reviews": [
                {
                    "id": "rev-br-1",
                    "production_id": "blade-runner-2049",
                    "author": "NeonNoirFan",
                    "rating": 9,
                    "headline": "Roger Deakins nakręcił najpiękniejszy wizualnie film dekady",
                    "comment": (
                        "Hipnotyczne tempo, pomarańczowe ruiny Las Vegas i filozoficzne pytanie o to, co czyni nas ludźmi."
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-22T22:15:00Z",
                    "likes_count": 17,
                    "user_id": None,
                    "is_approved": True,
                }
            ],
        },
        {
            "id": "stranger-things",
            "slug": "stranger-things",
            "title": "Stranger Things",
            "original_title": "Stranger Things",
            "media_type": "series",
            "year": 2016,
            "director": "Bracia Duffer",
            "duration": "4 sezony (34 odc.)",
            "country": "USA",
            "age_rating": "16+",
            "genres": ["Sci-Fi", "Horror", "Przygodowy"],
            "description": (
                "Gdy w sennym miasteczku Hawkins w stanie Indiana w tajemniczych okolicznościach znika "
                "dwunastoletni Will Byers, jego paczka przyjaciół, zrozpaczona matka oraz komendant policji "
                "odkrywają rządowe eksperymenty, dziewczynkę o telekinetycznych mocach i mroczny wymiar Upside Down."
            ),
            "cast": ["Millie Bobby Brown", "Finn Wolfhard", "Winona Ryder", "David Harbour", "Sadie Sink"],
            "poster_url": "assets/posters/stranger-things.svg",
            "backdrop_accent": "#ef4444",
            "base_rating": 8.4,
            "base_votes": 15,
            "featured": False,
            "trailer_quote": "Przyjaciele nie kłamią — nawet gdy po drugiej stronie czai się Druga Strona.",
            "created_at": "2026-12-09T11:30:00Z",
            "created_by_user_id": None,
            "is_verified": True,
            "reviews": [
                {
                    "id": "rev-st-1",
                    "production_id": "stranger-things",
                    "author": "HawkinsClub86",
                    "rating": 8,
                    "headline": "Czysta nostalgia za kinem przygodowym lat 80.",
                    "comment": (
                        "Syntezatorowy soundtrack, klimat Spielberga i Kinga, a czwarty sezon ze sceną Running Up That Hill to absolutny sztos!"
                    ),
                    "has_spoiler": False,
                    "created_at": "2026-12-23T18:50:00Z",
                    "likes_count": 16,
                    "user_id": None,
                    "is_approved": True,
                }
            ],
        },
    ]
