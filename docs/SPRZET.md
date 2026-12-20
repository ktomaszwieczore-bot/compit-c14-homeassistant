# Sprzęt i połączenia

## Instalacja referencyjna

Oryginalnie istniejąca sieć C14 łączy panel NANO ONE (MASTER, adres 41), regulator centrali wentylacyjnej AERO (adres 99) oraz regulator mieszacza R810 (adres 11). ESP32 jest dodatkowym uczestnikiem; nie przejmuje roli MASTER. Fizycznego modułu iNext nie było.

ESP32 jest klasycznym DevKit z ESP32 rev 3.1 (2 rdzenie), ustawienie esp32dev. Zastosowano dołączony zewnętrzny konwerter TTL–RS485 z automatycznym przełączaniem TX/RX. Nie ustalono modelu ani schematu jego płytki — **nie należy zakładać, że dowolny moduł MAX485 automatycznie przełącza kierunek albo toleruje logikę 3,3 V.** Konwertery z ręcznym DE/RE nie są objęte tym wariantem oprogramowania.

## Połączenia ograniczone do komunikacji

~~~text
ESP32                  Konwerter automatyczny             C14
┌───────────┐          ┌─────────────────┐         ┌────────────────┐
│ GPIO17 TX ├─────────>│ RXD / DI        │         │ NANO ONE       │
│ GPIO16 RX │<─────────┤ TXD / RO      A ├──── A ──┼ AERO           │
│ GND       ├──────────┤ GND           B ├──── B ──┼ R810           │
│ zasilanie │          │ VCC             │         │ istniejące A/B │
└───────────┘          └─────────────────┘         └────────────────┘
~~~

- **GPIO17** jest wyjściem UART ESP32, zatem łączy się z wejściem logicznym transceivera (często RXD/DI).
- **GPIO16** jest wejściem UART ESP32, zatem łączy się z wyjściem transceivera (często TXD/RO).
- GPIO19 używano kiedyś do diagnostyki lokalnej pętli UART; nie jest wymagany i nie jest podłączony w tym projekcie.
- Po stronie różnicowej dołącz A do A i B do B istniejącej sieci. Sprawdź oznaczenia w instrukcjach; niektóre urządzenia stosują odmienną konwencję A/B.
- Wspólną masę po stronie TTL realizuje się zgodnie z wymaganiami transceivera. Sygnał odniesienia magistrali (jeśli wymagany) podłącz tylko tak, jak przewiduje dokumentacja danego sprzętu. Dla izolowanego transceivera zachowaj izolację. Nie zwieraj mas różnych obwodów zasilających na podstawie samego schematu poglądowego.
- Użyj właściwego zasilania modułu, najlepiej odrębnego odpowiedniego zasilacza. Nie korzystaj bez weryfikacji z zacisku U+ na C14. ESP32 wymaga sygnałów logicznych odpowiednich dla 3,3 V; nie podawaj 5 V na jego GPIO.
- Transceiver nie może wymuszać stanu nadawania bez żądania. Jeżeli sieć po dołączeniu ESP32 działa niestabilnie, odłącz moduł i sprawdź jego parametry, A/B, lutowanie i stany spoczynkowe.
- Nie dokładaj automatycznie kolejnej terminacji 120 Ω ani dodatkowej polaryzacji do istniejącej działającej magistrali. Utrzymaj krótkie odgałęzienie i parametry instalacji.

**Prace wykonuj bez napięcia.** W sterownikach grzewczych i wentylacyjnych mogą występować obwody 230 V. Ten projekt opisuje wyłącznie niskonapięciowe połączenia komunikacyjne, nie zasilanie sieciowe, czynności wewnątrz regulatorów, modyfikację pomp, grzałek lub zabezpieczeń. Jeżeli nie ma bezpiecznego dostępu do zacisków, powierz montaż osobie z odpowiednimi kwalifikacjami.

## UART

| Parametr | Wartość |
|---|---|
| RX | GPIO16 |
| TX | GPIO17 |
| Baud rate | 9600 |
| Data bits | 8 |
| Parity | NONE |
| Stop bits | 1 |
| RX buffer | 512 |
| Kierunek | automatyczny transceiver, bez DE/RE w ESPHome |
| Grupowanie bufora diagnostycznego | 30 bajtów / 10 ms |

Prawidłowa komunikacja była możliwa po poprawieniu lutów i podłączeniu do GPIO16/17, a nie do standardowo opisanych RX/TX UART0. Nie zmieniaj UART loggera na tę samą parę pinów.

## Czego projekt nie wymaga

- Rozbierania, zmiany firmware'u lub odczytu pamięci sterowników COMPIT.
- Drugiego MASTER, emulacji panelu, odpinania NANO ONE.
- Fizycznego modułu iNext.
- HACS, chmury producenta ani dodatkowego serwera pośredniczącego.
- Modyfikacji ustawień ochrony kotła, bufora lub minimalnego przepływu.
- Sterowania wyjściem WIET, przekaźnikiem pompy lub napięciem zasilania.

Dodatkowy moduł RS485 jest fizycznie dołączany do istniejącej instalacji, dlatego nie oznacza to braku jakiegokolwiek wpływu na sieć. W razie problemu odłącz moduł, przywróć nastawy na panelu i zweryfikuj zachowanie urządzeń bez niego.
