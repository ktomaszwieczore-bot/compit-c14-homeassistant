# Notatki o protokole C14 — NANO ONE / AERO / R810

To opis obserwacji konkretnej instalacji z grudnia 2026; nie oficjalna dokumentacja COMPIT. Indeksy bajtów w tym dokumencie są **liczone od 0**. Adresy podano dziesiętnie i szesnastkowo.

## Topologia i ramki

| Urządzenie | Adres dziesiętny | Hex |
|---|---:|---|
| NANO ONE | 41 | 29 |
| R810 | 11 | 0B |
| AERO | 99 | 63 |
| Logiczny adres klienta używany w oknie iNext | 112 | 70 |

Sieć używa RS485 9600 8N1, ale obserwowane komunikaty C14 nie są standardowymi ramkami Modbus RTU. Oryginalny NANO ONE jest MASTER. W typowej obserwowanej cyklicznej wymianie powtarzały się ramki E4, E3, F0, E2, 81 i 8B.

Ramka ma 30 bajtów. Bajt 29 ma wartość 0x23. Sprawdzana suma kontrolna:

~~~text
checksum = (sum of bytes[0..29] ignoring bytes[2]) & 0x7F
~~~

To prosta suma modulo 128, **nie CRC Modbus**.

## Okno komunikacji

Pierwotna konfiguracja działająca jako dodatkowy MASTER powodowała skoki biegów i zakłócenia. Została odrzucona. Zamiast tego ESP32 odbiera ramkę F0 44 ... 29 ... 23, czeka około 40 ms po jej odebraniu i wysyła **jedną** operację, tylko jeśli została ręcznie zlecona. Typowy czas między okazjami do nadawania wynosił ok. 6–7 s. Rozkład czasów jest obserwacją, nie gwarancją dla innych urządzeń.

W wydaniu publicznym dozwolone są czytania R/T do wymienionych trzech adresów i zapisy wyłącznie do dwóch znanych rejestrów. Okno jest sprawdzane po walidacji długości i sumy. Nie ma cyklicznego narzucania nastaw, retry bez końca ani wysyłania podczas startu ESP32. Po 10 sekundach oczekujące polecenie wygasa.

## Format R / W / T

Żądanie (30 bajtów):

| Indeks | Zawartość |
|---:|---|
| 0 | 0x80 + adres docelowy |
| 1 | R = 0x52, W = 0x57, T = 0x54 |
| 2 | Suma modulo 128 |
| 3 | 0x70 — adres logiczny nadawcy |
| 4 | 0x00 w żądaniach z testu |
| 5–28 | Sześć pól czterobajtowych |
| 29 | 0x23 |

Każde pole składa się z reg_hi, reg_lo, val_hi, val_lo.
Numer rejestru: 128 × reg_hi + reg_lo.
Wartość surowa: 128 × val_hi + val_lo − 2000.

Zatem wartość surowa 0 jest kodowana jako 0F 50, 1 jako 0F 51, 4 jako 0F 54. Nieużywane sloty mają numer rejestru 0 i wartość kodowaną jako 0. Żądania R/T używają wartości 0. Nie stosować dzielenia każdego surowego rejestru przez 10 tylko dlatego, że logger biblioteki dodatkowo wypisuje wartość dziesiętną; jednostka zależy od rejestru.

Obserwowane odpowiedzi: F0 72 (r), F0 77 (w); 0x74 (t) jest typem przewidzianym w mapie upstream, bez potwierdzonej interpretacji wszystkich indeksów T na NANO ONE/R810. W odpowiedzi bajt 3 identyfikuje urządzenie źródłowe. Bajt 4 może różnić się między modelami (np. R810 odpowiadał z 0E).

### Przykładowe ramki żądań

**Odczyt NANO R108 (R):**

~~~text
A9 52 34 70 00 00 6C 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 23
~~~

**Zapis NANO R108=4, harmonogram (W):**

~~~text
A9 57 3D 70 00 00 6C 0F 54 00 00 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 23
~~~

W instalacji referencyjnej odpowiedź F0 77 ... 29 potwierdziła R108=4, a następna ramka nadawana przez NANO przeszła z ręcznego biegu 3 na harmonogram. Późniejszy test R108=2 ustawił bieg 1.

**R810 R61=0, zezwolenie ogrzewania:**

~~~text
8B 57 6C 70 00 00 3D 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 23
~~~

**R810 R61=1, programowo wyłączone ogrzewanie:**

~~~text
8B 57 6D 70 00 00 3D 0F 51 00 00 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 00 00 0F 50 23
~~~

Te przykłady służą do kontroli działania generatora, nie do samodzielnego cyklicznego wysyłania ramek poza oknem.

## Odczyt pasywny

### R810 (E4 21 ... 0B)

| Pole | Interpretacja obserwowana |
|---|---|
| B12 | Temperatura obiegu: B12 − 20 °C |
| B15 | Temperatura wyliczona: B15 − 20 °C |
| B14 | Odczyt wejścia ochrony bufora: B14 − 20 °C |
| B10, B11 | Temperatura zewnętrzna: (128 × B10 + B11 − 2000) / 10 °C |
| B28 & 0x20 | Zezwolenie programu ogrzewania: bit ustawiony = ON |
| B27 | Obserwowane 39 (ON), 79 (OFF) w analizowanym teście |

Podczas programowego wyłączania ogrzewania porównano odpowiedzi R1–96: jedynie R61 przeszedł z 0 na 1. Po przywróceniu ogrzewania odczyt R61 wrócił do 0. Poziom bitu B28 i wyliczona temperatura także się zmieniały. Nie badano pełnej logiki stanu fizycznego przekaźnika ani zachowania wszystkich zabezpieczeń. Nie używać nazwy encji historycznej „Pompa podlogowki” jako dowodu poboru prądu przez pompę.

### NANO ONE (E4 21 ... 29)

program = B27 & 0x07

| Program | Znaczenie |
|---:|---|
| 0 | Ręczny – bieg 3 |
| 1 | Ręczny – bieg 2 |
| 2 | Ręczny – bieg 1 |
| 3 | Ręczny – bieg 0 |
| 4 | Według zegara |
| 5 | Świąteczny |
| 6 | Poza domem |
| 7 | Nieznany |

bieg = (B28 >> 1) & 0x03 — bieg przekazywany przez panel. Zmiana rzeczywistej mocy AERO może zależeć od innych funkcji regulatora. Udostępniony zapis R108 używa tej samej mapy programu; odczyt R108=2 i przełączenie zdalne na program 4 oraz bieg 1 potwierdzono. Dla pozostałych programów mapowanie pochodzi ze zmian dokonanych na panelu, a użytkownik zgłosił działające sterowanie z dashboardu jako całość, bez osobnego logu zapisu każdego z siedmiu programów.

### AERO (E4 21 ... 63)

| Pole | Interpretacja obserwowana |
|---|---|
| B8 | 0x10–0x13: biegi 0–3, 0x14: wietrzenie |
| B22 | Moc zadana wentylacji (%) |
| B25, B26 | Wartości mocy wentylatorów obserwowane w procentach, nie obr/min |
| B9 | W testach WIET często zmieniało się o bit 0x20, ale nie zawsze |

Czas wietrzenia: E3 44 ... 29, B4 == 0x3B, B8 w minutach. W teście zmieniono czas z 15 na 4 min.

## Próby, które NIE przeszły

- Ustawienie NANO ONE R81=1 (według mapy dla NANO COLOR 2) otrzymało potwierdzenie W, lecz AERO pozostało na biegu 2, 60% i wietrzeniu OFF. Następnie przywrócono R81=0. Nie ma takiej akcji w repozytorium.
- Porównanie AERO R1–96 podczas wietrzenia i normalnej pracy nie wykazało zmian. Nie oznacza to, że żadna komenda boost nie istnieje; nie udało się jej ustalić.
- Odczyty części temperatur (np. czerpnia) w bibliotece upstream zwracały nieprawidłowe wartości lub unknown. Zostały wyłączone domyślnie. Nie wolno z nich wyprowadzać automatyki.
- Emulacja drugiego MASTER zakłócała pracę centrali; nie jest stosowana.
- GPIO19 była wyłącznie pętlą diagnostyczną podczas sprawdzania TX ESP32.

## Procedura weryfikacyjna po montażu

1. Potwierdź adresy, odczyty pasywne i brak zakłóceń.
2. Odczytaj adres 41, rejestry [108] oraz adres 11, rejestry [61].
3. Uruchom tylko dozwolony zapis po świadomym włączeniu enable_writes.
4. Sprawdź odpowiedź F0 77 z właściwego urządzenia i odczyt R. Porównaj stan z rzeczywistym panelem.
5. Przy braku reakcji, kolizji lub fragmentach nie ponawiaj agresywnie. Odłącz dodatkowy moduł, przywróć normalną pracę lokalnie i sprawdź warstwę fizyczną.
