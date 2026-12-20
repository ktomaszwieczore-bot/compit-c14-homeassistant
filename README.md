# COMPIT C14 → Home Assistant
### Nieoficjalna integracja NANO ONE, AERO i R810 przez ESPHome

Monitoring rekuperacji i ogrzewania podłogowego oraz sterowanie programami centrali wentylacyjnej z Home Assistant — lokalnie, przez istniejącą magistralę RS485/C14. Bez zmiany firmware'u sterowników COMPIT, bez zastępowania panelu NANO ONE i bez drugiego urządzenia MASTER.

[English summary](README.en.md) · [Sprzęt i połączenia](docs/SPRZET.md) · [Protokół i wyniki testów](docs/PROTOKOL.md) · [Bezpieczeństwo i odpowiedzialność](docs/BEZPIECZENSTWO.md)

> **Projekt społecznościowy i eksperymentalny.** Nie jest produktem, oficjalnym rozszerzeniem ani oprogramowaniem firmy COMPIT. Nie jest przez nią zatwierdzony ani wspierany. Przed podłączeniem i włączeniem sterowania zapoznaj się z klauzulą bezpieczeństwa i odpowiedzialności.

## 1. Funkcje i stan weryfikacji

| Funkcja | Status w instalacji referencyjnej |
|---|---|
| Temperatura pokojowa NANO ONE, temperatura zadana, wilgotność | Działały |
| Bieg, moc zadana wentylacji i wywiewu, temperatura nawiewu | Działały |
| Program NANO, harmonogram, sezon, bypass | Dostępne jako odczyty |
| Sterowanie NANO ONE: bieg 0, 1, 2, 3, harmonogram, świąteczny, poza domem | Udostępnione przez R108. Zapis harmonogramu i biegu 1 potwierdzono indywidualnie, pozostałe kody zidentyfikowano z programu panelu. Użytkownik potwierdził działanie całego dashboardu |
| Odczyt R810: temperatura obiegu podłogówki, temperatura wyliczona, temperatura zewnętrzna, odczyt wejścia ochrony bufora | Działały |
| Programowe włączenie/wyłączenie ogrzewania R810 | Działało przez R61 |
| Zezwolenie ogrzewania R810 | Działało; nie oznacza bezpośrednio stanu przekaźnika pompy |
| Aktywne wietrzenie i ustawiony czas | Odczyt działał przy aktywacji fizycznym wejściem WIET |
| Uruchamianie wietrzenia (boost) przez C14 | **Niepotwierdzone. Nie zaimplementowane w wydaniu publicznym** |
| Pozostałe pomiary AERO, m.in. czerpnia, sprawność i moc nawiewu | Eksperymentalne; domyślnie wyłączone |

Oprogramowanie ESPHome podczas testów: **2026.12.1** (klasyczny ESP32, rewizja 3.1). Wydanie repozytorium porządkuje i konsoliduje konfigurację referencyjną; nie jest plikiem binarnym wcześniej wgranym do urządzenia. Zachowano zaobserwowane formaty ramek i interfejs HA. Nie gwarantuje się zgodności z innymi wersjami, modelami ani topologiami C14.

## 2. Sprzęt

- **COMPIT NANO ONE** — oryginalny panel pokojowy, jedyny MASTER, adres 41.
- **COMPIT AERO** — regulator centrali wentylacyjnej, adres 99.
- **COMPIT R810** — regulator obiegu ogrzewania podłogowego, adres 11.
- **ESP32 DevKit** — klasyczne ESP32, konfiguracja esp32dev, Wi-Fi do Home Assistant.
- Zewnętrzny konwerter **TTL–RS485 z automatycznym przełączaniem nadawanie/odbiór**, zgodny z logiką 3,3 V ESP32. Dokładnego modelu płytki referencyjnej nie ustalono.
- Zasilanie i przewody odpowiednie dla wybranego modułu.

Nie jest potrzebne fizyczne urządzenie iNext. Nie używaj jednocześnie innego urządzenia zajmującego to samo okno komunikacji.

### Topologia

~~~text
            Home Assistant
                    │ Wi-Fi / szyfrowane API ESPHome
                 ESP32
       GPIO17 TX ──→ RXD / DI
       GPIO16 RX ←── TXD / RO
                    │
          konwerter TTL–RS485
                    │ A / B
                    ├──────────── NANO ONE (MASTER, 41)
                    ├──────────── AERO (99)
                    └──────────── R810 (11)
          istniejąca magistrala C14
~~~

ESP32 nie jest wpinany szeregowo zamiast któregokolwiek sterownika. Dołącza równolegle do istniejącej magistrali za pomocą transceivera.

| ESP32 | Konwerter | Funkcja |
|---|---|---|
| GPIO17 (TX) | wejście RXD / DI | Dane wysyłane do C14 |
| GPIO16 (RX) | wyjście TXD / RO | Dane odbierane z C14 |
| GND | GND po stronie TTL | Wspólne odniesienie logiczne |
| Właściwe zasilanie modułu | VCC | Według specyfikacji konwertera |
| — | zacisk RS485 A | Istniejąca linia A |
| — | zacisk RS485 B | Istniejąca linia B |

Nazwy RXD/TXD na modułach bywają nadawane z różnych perspektyw; kierunek sygnału musi być sprawdzony. Nie wolno podłączać przewodów RS485 A/B do GPIO ESP32 ani doprowadzać napięcia 5 V do jego wejść. Zasilanie modułu i odniesienie masy magistrali należy dobrać zgodnie z dokumentacją sprzętu. Szczegóły: [SPRZET.md](docs/SPRZET.md).

**Parametry UART:** 9600 bit/s, 8 bitów danych, brak parzystości, 1 bit stopu (9600 8N1), bufor RX 512 bajtów. W konfiguracji nie ma pinu DE/RE, ponieważ użyty konwerter sam przełącza kierunek.

## 3. Instalacja krok po kroku

### Krok 1 — ESPHome, sekrety i tryb monitorowania

1. Zainstaluj ESPHome Device Builder oraz integrację ESPHome w Home Assistant.
2. Utwórz urządzenie ESP32 albo skopiuj plik [esphome/c14.yaml](esphome/c14.yaml) do katalogu konfiguracji ESPHome. Domyślna nazwa węzła: c14.
3. Do własnego istniejącego pliku secrets.yaml w katalogu ESPHome dopisz pozycje z [esphome/secrets.example.yaml](esphome/secrets.example.yaml). Nie zastępuj dotychczasowych sekretów. Ustaw własną nazwę i hasło Wi-Fi, niezależne losowe hasła OTA i AP oraz własny klucz API.
4. Klucz API można wygenerować lokalnie, np. poleceniem poniżej lub w kreatorze ESPHome.

~~~bash
python -c "import secrets,base64; print(base64.b64encode(secrets.token_bytes(32)).decode())"
~~~

5. Pozostaw ustawienie **enable_writes: "false"**. Uruchom walidację, kompilację i wgraj program na **ESP32**, nie na sterowniki COMPIT.
6. Przy odłączonym zasilaniu wykonaj połączenia zgodnie z dokumentacją sprzętu. Po uruchomieniu sprawdź, czy oryginalne sterowniki pracują normalnie.
7. Dodaj ESP32 do Home Assistant. Otwórz logi ESPHome i porównaj odczyty z panelami urządzeń.

W trybie monitorowania nasz kod nie inicjuje samoczynnie transakcji R/W/T. Akcje diagnostyczne R/T są ręczne i faktycznie wysyłają ramkę. Do czysto pasywnej weryfikacji nie wywołuj ich. W bibliotece skonfigurowano wyłącznie funkcje odczytowe; przed wdrożeniem sprawdź też zachowanie pobranej wersji upstream.

**Nie publikuj secrets.yaml, pełnych logów, kluczy API lub BIN zawierającego własne dane.** Plik secrets.example.yaml zawiera jedynie symbole zastępcze, a nie działające dane dostępowe.

### Krok 2 — skrypty Home Assistant

Do istniejącego pliku scripts.yaml **dopisz** treść [homeassistant/scripts.yaml](homeassistant/scripts.yaml). Nie kasuj innych skryptów.

W standardowej konfiguracji HA plik jest włączony przez:

~~~yaml
script: !include scripts.yaml
~~~

Jeżeli ten wpis już istnieje, nie dodawaj go ponownie. W Home Assistant wybierz Narzędzia deweloperskie → Akcje i wykonaj:

~~~yaml
action: script.reload
~~~

Skrypty sterują jednym z siedmiu programów wentylacji, zezwalają na włączenie/wyłączenie R810 oraz wykonują kontrolny odczyt rejestrów. Przyciski dashboardu wywołują **natywne skrypty HA**, ponieważ bezpośrednie akcje ESPHome z kart nie działały prawidłowo na instalacji referencyjnej.

### Krok 3 — dashboard

1. Utwórz nowy dashboard (Ustawienia → Panele sterowania).
2. W jego menu edycji otwórz edytor surowej konfiguracji.
3. Wklej zawartość [homeassistant/dashboard.yaml](homeassistant/dashboard.yaml).
4. Zapisz i wyjdź z trybu edycji.

Panel korzysta wyłącznie z natywnych kart Home Assistant: Sections, Tile, Button, Gauge, History Graph i Entities. Nie wymaga HACS. Obejmuje wentylację, podłogówkę, klimat domu i diagnostykę.

Przykładowy prefiks encji w pliku to **compit_c14_**. Wyszukaj w Narzędziach deweloperskich → Stany encje swojego ESP32 i, jeśli potrzeba, zmień prefiks. Nazwa węzła c14 determinuje nazwy akcji ESPHome; przy innej nazwie dostosuj również skrypty HA.

### Krok 4 — świadome włączenie sterowania

Wykonuj tylko w sprawdzonej topologii i pod nadzorem. Porównaj stan i nastawy, zachowaj oryginalne zabezpieczenia oraz możliwość przywrócenia programu na panelu.

Najpierw wykonaj ręczny odczyt NANO ONE:

~~~yaml
action: esphome.c14_odczytaj_rejestry
data:
  adres: 41
  rejestry: [108]
~~~

Oczekuj odpowiedzi R w logu, a nie zmiany pracy urządzenia. Odczyt R810 analogicznie: adres 11, rejestr 61. Jeżeli odpowiedzi nie są zgodne z [opisem protokołu](docs/PROTOKOL.md), **nie włączaj zapisu**.

Gdy odczyt i praca sprzętu są prawidłowe, zmień w c14.yaml:

~~~yaml
substitutions:
  enable_writes: "true"
~~~

Ponownie skompiluj/wgraj program ESPHome. Testuj pojedyncze polecenia, odczekując na odpowiedź i zmianę stanu na oryginalnym panelu (około jeden cykl magistrali, w testach ok. 6–7 sekund).

**Bieg 1:**

~~~yaml
action: esphome.c14_ustaw_program_nano
data:
  program: 2
~~~

**Harmonogram:**

~~~yaml
action: esphome.c14_ustaw_program_nano
data:
  program: 4
~~~

**Programowe zezwolenie ogrzewania R810:**

~~~yaml
action: esphome.c14_ustaw_ogrzewanie_r810
data:
  wlaczone: true
~~~

Wartość false jest programowym zatrzymaniem ogrzewania, a nie bezpośrednim odcięciem przekaźnika/napięcia pompy. Nie używaj jej, jeśli obieg jest potrzebny do odbioru ciepła lub ochrony instalacji. Wykonaj krótki test tylko wtedy, gdy jest bezpieczny, i przywróć program.

W diagnostyce log odpowiedzi W potwierdza odebranie żądania, ale dopiero zgodny odczyt R oraz stan wysyłany w kolejnych ramkach oznacza rzeczywisty efekt. Nie ma optimistycznego zastępowania stanu czujników.

## 4. Mapa sterowania

### NANO ONE (adres 41) — R108

| Wartość surowa | Program |
|---:|---|
| 0 | Ręczny, bieg 3 |
| 1 | Ręczny, bieg 2 |
| 2 | Ręczny, bieg 1 |
| 3 | Ręczny, bieg 0 (Stop) |
| 4 | Według zegara |
| 5 | Program świąteczny |
| 6 | Poza domem |

### R810 (adres 11) — R61

| Wartość surowa | Zezwolenie programu ogrzewania |
|---:|---|
| 0 | Włączone |
| 1 | Wyłączone |

Wartości powstały na podstawie obserwacji własnej instalacji, a nie oficjalnej publicznej specyfikacji wszystkich wersji C14. Przy porównaniu skanów R1–96 R810 w stanie ON i OFF zmienił się tylko R61. Nie ma uniwersalnej mapy rejestrów dla wszystkich modeli NANO.

## 5. Komunikacja

ESP32 nasłuchuje istniejącej sieci, rozpoznaje ramki i udostępnia encje do Home Assistant. Żądania są kolejkowane pojedynczo. Nasz kod czeka na poprawną ramkę F0 44 ... 29, odczekuje 40 ms i wysyła jedną ramkę R/W/T. Nie rozsyła cyklicznie ustawień MASTER i nie przejmuje sterowania centralą.

Zapisy są ograniczone do dwóch dozwolonych rejestrów (NANO R108, R810 R61). Nie ma publicznej funkcji zapisu dowolnego rejestru. Żądanie wygasa po 10 sekundach i nie jest automatycznie ponawiane. W przypadku zajętej kolejki nowe polecenie zostaje odrzucone. Dalsze szczegóły w [PROTOKOL.md](docs/PROTOKOL.md).

Nie instaluj równocześnie innego integratora wysyłającego polecenia jako adres 112 i nie udostępniaj API ESPHome do publicznego Internetu.

## 6. Wietrzenie

W instalacji referencyjnej AERO zgłaszał aktywne wietrzenie i przechodził na 100% po uruchomieniu fizycznego wejścia WIET. Odczyt czasu wietrzenia i stanu działał. Zapis R81 do NANO ONE został potwierdzony ramką W, ale nie uruchomił realnego wietrzenia. Rejestry AERO R1–96 podczas obu stanów były takie same.

Dlatego w tym wydaniu **nie ma akcji uruchamiania boost przez C14**. W przyszłości można opracować osobne sterowanie fabrycznym wejściem WIET, zgodnie z instrukcją producenta, ale nie jest ono częścią tego projektu.

## 7. Pasywny nasłuch i diagnostyka

Narzędzie [tools/compit_sniffer.py](tools/compit_sniffer.py) umożliwia pasywny zapis danych z adaptera USB–RS485, niezależnie od ESP32.

~~~bash
python -m pip install pyserial
python tools/compit_sniffer.py COM6
~~~

Zastąp COM6 rzeczywistym portem, np. na Linuxie /dev/ttyUSB0. Na Windowsie obsługiwane są znaczniki klawiszowe. Program nie wywołuje operacji zapisu na porcie szeregowym; zapisuje dane do lokalnego TXT. Wybierz adapter, który podczas nieaktywnego nadawania nie blokuje magistrali. Nie publikuj plików zawierających dane prywatne lub pełne logi sieciowe.

## 8. Bezpieczeństwo, odpowiedzialność i własność intelektualna

**Projekt jest nieoficjalnym, niezależnym projektem społecznościowym.** Jego jedynym celem jest umożliwienie interoperacyjności własnych, legalnie posiadanych urządzeń z Home Assistant oraz ich monitorowanie i ograniczone sterowanie za pośrednictwem istniejącego interfejsu komunikacyjnego C14.

Projekt nie wymaga modyfikacji oryginalnej elektroniki, ingerencji w firmware, rozbierania ani odczytywania pamięci sterowników COMPIT. Zewnętrzny ESP32 nie zastępuje regulatorów ani ich funkcji zabezpieczających; odbiera i nadaje ramki na magistrali RS485. Podłączenie dodatkowego urządzenia i zmiana nastaw to jednak rzeczywiste działania w instalacji, które mogą wpłynąć na jej pracę.

Autor udostępnia kod i dokumentację w stanie „tak jak są”, bez gwarancji poprawności, bezpieczeństwa, przydatności do określonego celu lub kompatybilności z jakąkolwiek wersją sprzętu i oprogramowania. Użytkownik korzysta z projektu dobrowolnie i na własne ryzyko, samodzielnie odpowiadając za prawidłowy montaż, konfigurację, testy i nadzór nad instalacją.

W maksymalnym zakresie dopuszczonym przez obowiązujące przepisy prawa autor i osoby współtworzące projekt nie ponoszą odpowiedzialności za szkody bezpośrednie ani pośrednie wynikające z jego wykorzystania, w szczególności za uszkodzenia sterowników, ESP32, instalacji wentylacyjnej lub grzewczej, utratę danych, przerwy w pracy lub koszty serwisu. Powyższa klauzula nie wyłącza odpowiedzialności w przypadkach, w których jej wyłączenie jest prawnie niedopuszczalne.

Wszystkie nazwy produktów, nazwy handlowe, znaki towarowe, oprogramowanie firmowe oraz prawa własności intelektualnej należą do ich właściwych uprawnionych podmiotów. Nazwy COMPIT, C14, NANO ONE, AERO, R810 i iNext są używane wyłącznie do identyfikacji współpracujących urządzeń i protokołu. Projekt nie jest powiązany z producentem, nie sugeruje jego zgody, autoryzacji lub wsparcia i nie zawiera jego kodu źródłowego, firmware'u, kluczy, dokumentacji skopiowanej w całości ani znaków graficznych. Autor nie rości sobie praw do protokołu, produktów lub własności intelektualnej firmy COMPIT. Projekt nie ma na celu naruszania praw własności intelektualnej producenta ani osób trzecich. Szczegóły komunikacji opisano na podstawie obserwacji urządzeń, bez modyfikowania ich oprogramowania. Użytkownik powinien przestrzegać obowiązujących przepisów, instrukcji producenta i warunków licencji.

Oprogramowanie nie jest certyfikowanym układem bezpieczeństwa, nie zastępuje zabezpieczeń producenta i nie może być jedynym mechanizmem ochrony instalacji. Nie służy do sterowania urządzeniami, do których użytkownik nie ma uprawnionego dostępu.

Pełne zalecenia: [BEZPIECZENSTWO.md](docs/BEZPIECZENSTWO.md).

## 9. Źródła i podziękowania

- [d-lebed/esphome-awenta-auros](https://github.com/d-lebed/esphome-awenta-auros) — niezależny komponent ESPHome wykorzystywany jako zewnętrzna zależność do odczytu AERO/NANO, licencja Apache-2.0. Projekt ten dotyczy przede wszystkim NANO COLOR 2; nie należy przenosić jego mapy rejestrów automatycznie na NANO ONE.
- [COMPIT – AERO 4A2](https://compit.pl/produkty/sterowniki-wentylacji/3-sterownik-centrali-wentylacyjnej-aero4) — informacje o produkcie, instrukcja obsługi producenta.
- [COMPIT – R810](https://compit.pl/produkty/sterowniki-instalacji/43-pogodowy-regulator-temperatury-obiegu-grzewczego-r810) — informacje o regulatorze i instrukcja.
- [ESPHome UART](https://esphome.io/components/uart/), [Native API](https://esphome.io/components/api/), [Script](https://esphome.io/components/script/).
- [Home Assistant – skrypty](https://www.home-assistant.io/integrations/script/), [dashboard Sections](https://www.home-assistant.io/dashboards/sections/).

Nie dołączono kopii kodu źródłowego komponentu upstream ani dokumentów producenta. Komponent jest pobierany przez własny mechanizm ESPHome. Commit używany w instalacji referencyjnej nie został zapisany. Dla wdrożenia po testach warto ustalić i przypiąć sprawdzoną wersję zależności.

## 10. Struktura repozytorium i walidacja

~~~text
esphome/c14.yaml                  Kompletna konfiguracja ESPHome
esphome/secrets.example.yaml      Przykład kluczy i haseł (bez sekretów)
homeassistant/scripts.yaml        Skrypty HA, do dopisania
homeassistant/dashboard.yaml      Dashboard bez HACS
docs/SPRZET.md                    Sprzęt i połączenia
docs/PROTOKOL.md                  Mapowanie, ramki i ograniczenia
docs/BEZPIECZENSTWO.md            Pełne ostrzeżenia i klauzula
tools/compit_sniffer.py           Pasywny nasłuch Windows/Linux
tests/validate.py                 Walidacja plików i testy ramek
README.en.md                     English summary
LICENSE                         Licencja własnych plików projektu
~~~

Walidacja offline:

~~~bash
python -m pip install pyyaml
python tests/validate.py
~~~

Testy wykorzystują Python i kompilator C++ (g++ lub zgodny dostępny jako CXX). Sprawdzają składnię YAML, powiązania kart i skryptów, kompilują blok konstrukcji ramek oraz porównują go z udokumentowanymi przykładami. **Nie zastępują pełnej kompilacji firmware'u ESPHome ani testu na fizycznym urządzeniu.** W środowisku przygotowania tej paczki ESPHome nie było zainstalowane, dlatego pełne esphome config i esphome compile należy wykonać w docelowym środowisku po uzupełnieniu sekretów.

## Licencja

Pliki własne projektu są przygotowane do udostępnienia na licencji MIT (patrz [LICENSE](LICENSE)). Licencja nie obejmuje nazwy, sprzętu, firmware'u, znaków towarowych i własności intelektualnej osób trzecich. Zewnętrzny komponent d-lebed jest udostępniany przez jego autora na odrębnej licencji Apache-2.0.
