# Bezpieczeństwo, odpowiedzialność i niezależność projektu

## Klauzula PL

**Projekt jest niezależny i nieoficjalny.** Nie powstał na zlecenie firmy COMPIT, nie stanowi oficjalnego produktu tej firmy i nie sugeruje jej autoryzacji, aprobaty, współpracy ani wsparcia.

Celem projektu jest umożliwienie współpracy własnych, legalnie posiadanych urządzeń z Home Assistant w celach edukacyjnych i związanych z interoperacyjnością. Projekt nie wymaga ingerencji w oryginalną elektronikę, zmiany firmware'u, odczytywania pamięci wewnętrznej ani uzyskiwania dostępu do kodu źródłowego sterowników. ESP32 jest zewnętrznym urządzeniem komunikacyjnym, które odbiera i nadaje ramki za pośrednictwem istniejącej magistrali RS485/C14. Nie przejmuje sterowania nadrzędnego ani nie zastępuje oryginalnych algorytmów regulacji, zabezpieczeń i paneli. Dodatkowy transceiver fizycznie łączy się z magistralą, a komendy mogą zmieniać nastawy urządzeń; nie należy traktować tego jako zapewnienia całkowitego braku wpływu na pracę instalacji.

Projekt nie ma na celu naruszania praw własności intelektualnej producenta ani osób trzecich. Autor nie rości sobie żadnych praw do produktów, firmware'u, protokołu komunikacyjnego, znaków towarowych ani innej własności intelektualnej COMPIT lub osób trzecich. Nazwy produktów użyte w projekcie służą wyłącznie identyfikacji urządzeń. Projekt nie zawiera kopii zastrzeżonego oprogramowania producenta, jego kodu źródłowego, firmware'u, kluczy ani dokumentacji skopiowanej w całości. Własne pliki projektu i zewnętrzne zależności podlegają odpowiednim odrębnym licencjom.

Kod i dokumentacja są dostarczane w stanie „tak jak są”, bez gwarancji poprawności, bezpieczeństwa, przydatności do określonego zastosowania, kompatybilności lub ciągłości działania. Projekt ma charakter eksperymentalny. Wyniki na jednym zestawie sprzętu nie stanowią gwarancji prawidłowego działania na innym sprzęcie, wersji firmware'u, topologii lub konfiguracji.

Użytkownik korzysta z projektu dobrowolnie i na własne ryzyko, na urządzeniach, do których ma uprawniony dostęp, samodzielnie odpowiadając za dobór sprzętu, jego montaż, przestrzeganie instrukcji producenta, konfigurację, weryfikację działania i nadzór nad instalacją. W maksymalnym zakresie dopuszczonym przez obowiązujące prawo autor i współtwórcy nie ponoszą odpowiedzialności za straty, szkody bezpośrednie lub pośrednie, uszkodzenia urządzeń COMPIT, ESP32, instalacji grzewczej, wentylacyjnej lub innych urządzeń, zakłócenia i przerwy w pracy, utratę danych, koszty naprawy albo serwisu, będące skutkiem korzystania z projektu lub niemożności korzystania z niego. Nie wyłącza się odpowiedzialności, której nie można prawnie wyłączyć.

Projekt nie jest certyfikowanym urządzeniem automatyki bezpieczeństwa. Oryginalne zabezpieczenia, instrukcje, wymagania elektryczne, zasady bezpieczeństwa i lokalne przepisy mają zawsze pierwszeństwo. W razie nieprawidłowości należy przerwać testy, odłączyć dodatkowy moduł i przywrócić normalną pracę sterowników za pomocą paneli producenta.

> Klauzula określa zamierzone warunki udostępnienia projektu; nie stanowi gwarancji ochrony prawnej ani porady prawnej. Jej skuteczność zależy od prawa i konkretnych okoliczności.

## Minimalne zasady użytkowania

- Testuj w pierwszej kolejności bez zapisów: enable_writes: "false".
- Weryfikuj funkcje i adresy w odniesieniu do własnej instalacji oraz wersji firmware.
- Pozostaw jednego MASTER. Nie współużywaj z innym urządzeniem korzystającym z tego samego adresu/okna iNext.
- Nie zmieniaj rejestrów ochronnych. Nie wolno omijać interlocków, termostatów bezpieczeństwa ani wymuszać zasilania pompy czy grzałek.
- Zatrzymanie ogrzewania R810 nie jest testem bezpiecznym w każdych warunkach; może ograniczyć przepływ i odbiór ciepła. Nie wykonuj go, gdy grozi to przegrzaniem, zamarzaniem lub naruszeniem ochrony hydraulicznej.
- Zatrzymanie wentylacji wpływa na wymianę powietrza. Nie zatrzymuj jej, gdy jest konieczna ze względów bezpieczeństwa (np. urządzenia spalające paliwo, wymagane przewietrzanie).
- Nie pozostawiaj testów przełączania bez nadzoru. Potwierdź wynik na panelu i w logach, zachowaj możliwość ręcznego przywrócenia pracy.
- Nie opieraj automatyki zabezpieczającej na encjach projektu, tym bardziej na niezweryfikowanych wartościach.
- Nie publikuj prywatnej konfiguracji z kluczami i hasłami.
- Zabezpiecz dostęp do HA i ESPHome, nie wystawiaj portów API/OTA publicznie.

## English disclaimer

This is an independent, unofficial community interoperability project. It is not affiliated with, endorsed by, sponsored by or supported by COMPIT or any other manufacturer. Product and brand names are used solely to identify compatible devices. The project does not claim ownership of any manufacturer's intellectual property or protocol, and does not include proprietary controller source code, firmware, keys or copied manuals. Its purpose is to allow communication with lawfully owned devices through their existing external RS-485/C14 interface.

No modification of the original controllers' electronics or firmware is required. An external ESP32 receives and transmits messages on the existing bus. Adding equipment to the bus and changing device settings can nevertheless affect operation. The original controller remains responsible for control and protective functions; this software is not a safety-rated controller.

Software and documentation are provided **AS IS**, without warranties of correctness, safety, fitness for a particular purpose, compatibility or uninterrupted operation. Use is voluntary and at the user's own risk. To the maximum extent permitted by applicable law, the author and contributors disclaim liability for damages, equipment failures, heating or ventilation failures, data loss, downtime, service or repair costs, and other direct or indirect losses resulting from use or inability to use the project. Nothing excludes liability that cannot lawfully be excluded.

The user is responsible for installation, safe configuration, qualification requirements, adherence to manufacturer instructions and applicable law, supervision and validation. If abnormal behavior occurs, stop testing, disconnect the additional module and restore normal operation using the original controls.
