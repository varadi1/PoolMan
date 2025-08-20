  # PoolMan szoftver felhasználói igényei

  Ebben a dokumentumban a PoolMan szoftver felhasználói igényeit foglaljuk össze.

# PoolMan szoftver felhasználói igényei

---
Verzió: 2.0
Utolsó frissítés: 2025-08-19
Készítette: [Váradi Imre]
---

# Cél

A NEÜ Zrt. Számára készülő belső fejlesztés specifikációja, ami a SharePoint site egyszerű felhasználók által megugorható beállításraira, a szerződések és a kapcsolódó eseti megrendelések és azok teljesítésének nyomonkövetését célozza. 
A NEÜ Zrt. rendelkezik SharePoint licensszel, ugyanakkor annak dokumentumtár beállítása már magasabb szakértői szakértelmet igényel, mint amivel jelenleg rutinszerűen rendelkezik. Ezért van szükség egy olyan eszközre, mellyel könnyedén, egyszerűen lehet az új megrendelésekhez és szerződésekhez a különböző szintű jogosultságokat beállítani. 
A NEÜ Zrt. számára készülő belső fejlesztés, amely arra a célra fog szolgálni, hogy az egyes SharePoint Dokumentárban tárolt szerződésekhez kapcsolódó megrendeléseket könnyen, egyszerűen nyomon lehessen követni.

Jelenleg a szerződések nyomon követése és az eseti megrendelések nyomon követése Excel táblában történik, a kapcsolódó dokumentumok pedig szinkronizált mapparendszerben vannak, de nem a SharePoint felületén.
Célunk az átláthatóság növelése, a nyomonkövethetőség, és annak biztosítása, hogy mindig pontosan tudjuk, hogy milyen eseti megrendelő mikor került kiadásra. 
Szeretnénk, hogy dokumentáltan lássuk azt, hogy az érintett szerződött partner megkapta a megrendelést, nyomon tudjuk követni a feltöltött dokumentumokat, például az eredménytermékeket, a szakértők önéletrajzait és nyilatkozatait, illetve a szerződésekhez és megrendelésekhez kapcsolódó egyéb dokumentumokat. 

Szeretnénk sablonokkal dolgozni, amelyek olyan felhasználókat is alkalmassá tesznek a rendszer kezelésére, akiknek ez egyébként túl bonyolult volna. 

## Felhasználó köre

1. A NEÜ Zrt. belső dolgozói.
   1.1. Szuperadmin, aki a szerződéseket nyilvántartja, kezeli, új szerződéseket tud felvinni, rálát minden részére a rendszernek.
   1.2. A szakmai munkatársak, akik az egyes eseti megrendelések szakmai tartalmához kell, hogy hozzáférjenek 
   1.3. A pénzügy munkatársai, akik az egyes megrendeléseket és szerződéseket pénzügyi szempontból kell, hogy lássanak és vizsgálhassanak. 

2.Külső szerződött partnerek. 
    2.1. A külső szerződött partnerek adminisztrátorai.
    2.2. A külső szerződött partnerek teljesítéséhez kapcsolódó szakértők. 

**Fontos:** A fenti felhasználói csoportok közül csak a Szuperadmin használja közvetlenül az adminisztrációs rendszert (PoolMan). 
Minden más felhasználó a SharePoint felületen keresztül végzi a munkáját, ahol csak a számára releváns dokumentumokat és mappákat látja. Az adminisztrációs rendszer a háttérben automatikusan kezeli a SharePoint beállításokat, jogosultságokat és struktúrákat.

## Rendszer architektúra és felhasználói hozzáférés

### Kétszintű rendszer felépítés

A tervezett megoldás két, egymással integrált komponensből áll:

1. **Adminisztrációs és beállító alkalmazás (PoolMan2)**
   - Ezt a rendszert csak a NEÜ Szuperadmin használja
   - Feladata a SharePoint struktúrák automatikus létrehozása és karbantartása
   - Biztosítja a szerződések, megrendelések, partnerek központi nyilvántartását
   - Statisztikai kimutatásokat és riportokat generál
   - Automatikusan létrehozza és konfigurálja a SharePoint mappákat, jogosultságokat, felhasználókat
   - Backend adatbázisban tárolja a metaadatokat és kapcsolatokat

2. **SharePoint felület (végfelhasználói munkaterület)**
   - Ezt használják a NEÜ munkatársak, partnerek és szakértők a napi munkájuk során
   - Az adminisztrációs rendszer által automatikusan létrehozott és karbantartott környezet
   - Itt történik a dokumentumok feltöltése, megtekintése, jóváhagyása
   - A felhasználók csak a számukra releváns mappákat és dokumentumokat látják a jogosultságaik alapján
   - Nem látják és nem is kell ismerniük a háttérben futó adminisztrációs rendszert

### Munkafolyamat

1. **Szuperadmin** az adminisztrációs rendszerben létrehoz egy új eseti megrendelést
2. A rendszer **automatikusan**:
   - Létrehozza a megfelelő SharePoint mappastruktúrát
   - Beállítja a jogosultsági csoportokat
   - Hozzáadja a szükséges felhasználókat
   - Értesítést küld az érintetteknek
3. A **végfelhasználók** (NEÜ munkatársak, partnerek, szakértők) a SharePoint-on dolgoznak
4. Az adminisztrációs rendszer **monitorozza** a SharePoint aktivitást és statisztikákat készít

# Funkciók

## Rendszer komponensek

### Adminisztrációs modul (Backend - csak Szuperadmin)

- Törzsadatok karbantartása (szerződések, partnerek, programok)
- SharePoint struktúrák automatikus generálása
- Jogosultságkezelés és felhasználó-menedzsment
- Riportok és statisztikák készítése
- Rendszerbeállítások és sablonok kezelése

### SharePoint munkaterület (Frontend - minden felhasználó)

- Dokumentumfeltöltés és -letöltés
- Megrendelések és teljesítések dokumentumainak kezelése
- Értesítések és határidők követése
- Kollaboráció a projekt résztvevőivel


## Magyarázatok
**PoolMan**: Ez a szoftver, amit most specifikálunk. 
**NEÜ Program**: A NEÜ programok olyan feladatok, konstrukciók, projektek, melyeket a NEÜ Zrt. végez. Ezek általában támogatási konstrukciók keretében megvalósuló szakmai programok, amelyekhez az eseti megrendelések kapcsolódnak."
**Sablon**: A sablonok előre definiált mappa struktúrák és jogosultsági beállítások, amelyek automatikusan alkalmazódnak új eseti megrendelők létrehozásakor.
**NEÜ**: Nemzeti Energia Ügynökség Zrt. 
**EKR**: elektronikus közbeszerzési rendszer
**TIG**: teljesítésigazolás
**szakértő**: speciális felhasználó, egy személy a rendszerben (egyedi email alapján), eseti megrendelőnként definiált szerepe van


## Nyilvántartások:

1. Szerződések [Szerződések]
2. Eseti megrendelések [Eseti Megrendelők]
3. NEÜ programok [Programok]
4. Szerződött partnerek [Partnerek]
5. Szakértők [Szakértők]
6. Jogosultsági csoportok [Jogosultsági Csoportok]
7. Felhasználók [Felhasználók]
8. Sablonok [Sablonok]

### [Jogosultsági csoportok] lehetnek:

1. Szerződés NEÜ Admin
2. Szerződés NEÜ pénzügy
3. NEÜ programcsoportonként egy csoport  
4. Szerződéses partner szakértő
5. Szerződéses partner admin
6. tetszőleges új csoport

## Nyilvántartások kapcsolatai
### [Szerződések] kapcsolatai:
[Szerződések] önmagukban csak a szerződések alapadatait tartják nyilván az összes kapcsolódó információ az egyéb nyilvántartásokból jön.

1. Minden szerződéshez kapcsolódóik egy, vagy több szerződött partner [Partnerek]
2. A szerződésekhez kapcsolódik egy vagy több eseti megrendelő [Eseti Megrendelők]

### [Eseti megrendelők] kapcsolatai
Eseti megrendelések egy konkrét szerződésen [Szerződések] belül a konkrétan lehívott feladatoknak a részletezése.

1. Szerződés amihez kapcsolódik [Szerződések]. Egy eseti magrendelő csak egy szerződéshez kapcsolódhat, de egy szerződéshez kapcsolódhat bármennyi eseti megrendelő (0-végtelen)
2. Szerződött Partner [Partnerek], akitől a megrendelés lehívásra kerül, ez csak olyan lehet, aki a szerződéshez [Szerződések] rögzített partner is egyben. Olyan Partner tehát nem lehet, aki a kapcsolódó szerződésben nem szerződött partner.
3. A kapcsolódó [Partnerek] rögzíthetnek általuk regisztrált szakértőket    [Szakértők] az egyes megrendelésekhez [Eseti Megrendelők]
4. Kapcsolódó NEÜ program [Programok]. Egy eseti megrendelő egy, vagy több programhoz is kapcsolódhat, de alapértelmezés szerint csak egyhez kapcsolódik. 

### Szerződött Partnerek, a [Partnerek] kapcsolatai

	1. Egy szerződött partner [Partnerek] mindenképpen egy szerződéshez [Szerződések] kapcsolódik, de egy szerződött partner akár több szerződéshez is kapcsolódhat
	2. Bármelyik kapcsolt szerződéshez [Szerződések] kapcsolódó eseti megrendelés [Eseti Megrendelők] kapcsolódhat a partnerhez [Partnerek]. Tehát egy eseti megrendelés egy partnerhez kapcsolódik, egy partnerhez több eseti megrendelés is kapcsolódhat egy vagy több szerződés keretén belül.
	3. A partnerhez [Partnerek] kapcsolódóan rögzítjük a külső szakértőket [Szakértők]. Egy szakértő személy többször is rögzíthető a rendszerben, minden partnernél külön szakértő rekordként. Ez biztosítja, hogy partnereként eltérő dokumentumok és jogosultságok legyenek kezelhetők. Természetesen egy partner több szakértőt is rögzíthet. A rögzítés történhet általánosan (partner megrendelésekhez nem kapcsolódó listájához), vagy eseti megrendelőhöz [Eseti Megrendelők] kapcsolódóan.
	4. A szerződött partnerek [Partnerek] megadhatják mely felhasználókat  [Felhasználók] szeretnék szerződött partner adminként, és melyeket közreműködő szakértőként hozzáadni a rendszerhez. Tehát a szerződött partnereknek rögzítenek egy felhasználó listát is.

	
### [Szakértők]  kapcsolatai

	1. A teljesítésbe bevont szakértők [Szakértők] első sorban a partnerekhez [Partnerek] vannak rendelve. Egy szakértő legfeljebb egy partnerhez lehet rendelve, de egy partnernek több szakértője is lehet. 
	2. Egy szakértő azonban kapcsolódik az eseti megrendelésekhez [Eseti Megrendelők] is, amelyben részt vesz. Egy szakértő több eseti megrendelés teljesítésében is részt vehet és egy eseti megrendelésben több szakértő is lehet. 
	3. A szakértők olyan felhasználók [Felhasználók], akiket a Partnerek rögzítenek a rendszerben és kapcsolódnak hozzájuk dokumentumok (CV, nyilatkozatok, stb.). 

### [Jogosultsági csoportok] kapcsolatai

#### Alapcsoportok (rendszerszinten):

- NEÜ Szuperadmin - teljes hozzáférés
- NEÜ Admin - szerződéskezelés
- NEÜ Pénzügy - pénzügyi áttekintés
- NEÜ Szakmai - programok kezelése

#### Dinamikus csoportok (automatikusan generált):
Jogosultsági csoportok automatikusan létrejönnek, amikor hozzáadunk új partnert vagy új szerződést. 
	* Minden szerződéshez: 1 db NEÜ admin + 1 db NEÜ pénzügy csoport
	* Minden szerződés-partner párhoz: 1 db partner admin + 1 db partner szakértő csoport
	* Minden programhoz: 1 db program csoport

- Szerződésenként: 1 db vegyes NEÜ csoport (admin + pénzügy együtt)
- Partnerenként: 1 db partner csoport (admin és szakértők együtt)
- Programonként: 1 db program csoport


### [Felhasználók] kapcsolatai

1. Minden felhasználó [Felhasználó] tagja egy, vagy több jogosultsági csoportnak [Jogosultsági csoport]. 
	2. Vannak NEÜ belső felhasználók, ezek az Azure AD-ből jelölhetők ki.
	3. Vannak külső felhasználók, ezek pedig az Azure AD-be, mint külső felhasználók lesznek hozzáadva, amikor lejár a feladatuk, akkor törölve.

## Folyamatok

### Szerződés menedzsment [Adminisztrációs rendszer]

1. Új szerződés [Szerződések] felvitele, meglévő módosítása, lezárása
2. Partnerek [Partnerek] szerződéshez rendelése
3. Szerződéshez kapcsolódó eseti megrendelők [Eseti Megrendelők]  listázása
4. Szerződéssel kapcsolatos kimutatások. (Pl: teljes keret, megrendelt összeg, teljesített összeg, kifizetett összeg, stb.)

### Partner menedzsment [Adminisztrációs rendszer]

1. Új partner [Partnerek] felvitele, meglévő módosítása
2. Partnerek [Partnerek] szerződéshez rendelése
3. Partnerhez kapcsolódó szerződések [Szerződések], eseti megrendelők [Eseti Megrendelők]  listázása
4. Szakértők [Szakértők] partnerekhez rendelése, törlése
5. Szakértők önéletrajzainak, egyéb dokumentumainak feltöltése, módosítása
6. Partnerek tömeges importja
7. Szerződéssel kapcsolatos kimutatások. (Pl: partnertől megrendelt összeg HUF, teljesített összeg HUF, kifizetett összeg HUF, stb.)

### NEÜ Programok [Adminisztrációs rendszer]

1. Új programok [Programok] felvitele, meglévő módosítása, lezárása
2. Kapcsolódó eseti megrendelők [Eseti Megrendelők] kiválasztása
3. Programokkal kapcsolatos kimutatások. (Pl: programban megrendelt összeg, teljesített összeg, kifizetett összeg, stb.)

### Eseti megrendelők menedzsmentje [Adminisztrációs rendszer]

1. Új eseti megrendelő [Eseti Megrendelők]  felvitele, meglévő módosítása, lezárása
2. Eseti megrendeléshez kapcsolható sablonok [Sablonok] listázása, kiválasztása és eseti megrendelőhöz rendelése, összerendelés módosítása
3. Potenciális partnerek [Partnerek] listázása, kiválasztása és eseti megrendelőhöz rendelése, összerendelés módosítása
4.  Potenciális szakértők [Szakértők] listázása, kiválasztása és eseti megrendelőhöz rendelése, összerendelés módosítása

### Sablonok menedzsmentje [Adminisztrációs rendszer]

1. új mappa struktúra, jogosultsági sablon felvitele, meglévő módosítása, törlése (használatban lévő sablon esetében csak az új felhasználás esetén érvényesül a változás, visszamenőleg nem.

### Jogosultsági csoportok menedzsmentje [Adminisztrációs rendszer]

1. új csoportok létrehozása, meglévők módosítása, törlése
2. listázása meglévő csoportoknak szűrések (szerződések, partnerek, programok szerint), sorba rendezés

### Felhasználókezelés [Adminisztrációs rendszer]

1. új felhasználó létrehozása, meglévők módosítása, törlése
2. listázása meglévő felhasználóknak szűrések (jogosultsági csoportok, szerződések, partnerek, programok, szabad szöveges mező szerint), sorba rendezés
3. listából kijelölt felhasználók jogosultsági csoporthoz történő hozzárendelése
4. Szakértők, vagy egyéb felhasználók tömeges importja, exportja

### Adatmodell kapcsolatok tisztázása
Egy-sok kapcsolatok egyértelműsítése:
Szerződés (1) --- (N) Partner (egy szerződéshez több partner tartozhat)
Szerződés (1) --- (N) Eseti megrendelő
Szerződés (N) --- (N) Partner (köztes tábla szükséges) (egy partner több szerződésben is lehet)
Partner (1) --- (N) Szakértő 
Partner (1) --- (N) Felhasználó
Eseti megrendelő (1) --- (1) Partner (csak egy partner teljesítheti)
Eseti megrendelő (N) --- (N) Szakértő (köztes tábla)
Eseti megrendelő (N) --- (N) Program (köztes tábla)
Program (1) --- (N) Eseti megrendelő
Jogosultsági csoport (N) --- (N) Felhasználó (köztes tábla)


## Jellemző folyamat lépések
### Új eseti megrendelő kiadása

1. Super Admin User az adminisztrációs rendszerben kiválasztja a szerződést [Szerződések]
2. User kiválasztja a partnert [Partnerek]
3. User kiválasztja a programot [Programok]
4. User beállítja az egyedi értékeket és elmenti az adatlapot
5. A rendszer automatikusan létrehozza a SharePoint mappastruktúrát és beállítja a jogosultságokat
6. Amikor kiküldésre kerül a Partnernek a megrendelés, akkor az email értesítést kap és bejelentkezik a SharePoint-ra
7. Partner a SharePoint felületen rögzíti a bevonni kívánt szakértők névsorát
8. Partner, vagy szakértői a SharePoint-on töltik fel a szükséges dokumentumokat a felkészülési határidő lejárta előtt
9. NEÜ User a SharePoint-on ellenőrzi és esetleg pótlást kér, ha jóváhagyja, akkor indul a megvalósítási időszak
10. A megvalósítás során Super Admin az adminisztrációs rendszerben updateli a státuszt, hogy az előrehaladás naprakészen követhető legyen, végül pedig lezárja. A változások automatikusan megjelennek a SharePoint-on az érintettek számára.

## Adatkörök 
Az alábbi adatkörök minimum meghatározott adatkörök, mely szükség esetén bővíthető, de ezekből el nem lehet hagyni. 

### Szerződések

- sematikus elnevezés (évszám, sorszám, téma alapján: pl: 25_001_szakértői pool)
- érvényesség ideje (pl. 2025.01.01 - 2025.03.31, vagy 2025.02.02-től keretösszeg kimerüléséig)
- Szerződő felek (egy, vagy több patrner [Partnerek])
- Eseti megrendelések (egy, vagy több eseti megrendelő [Eseti Megrendelők])
- Keretösszeg (HUF)
- Lehívott összeg (automatikusan számított)
- Fennmaradó keret (automatikusan számított)
- Szerződés típusa (keretszerződés / egyedi szerződés)
- Kapcsolattartók (NEÜ oldal / Partner oldal)

### Eseti megrendelők

- kapcsolódó szerződés [Szerződések]
- sematikus elnevezés (szerződésszám, Eseti megrendelő sorszáma, dátum: pl: 25_001_E002_ 250801) 
- teljesítő partner neve [Partnerek]
- kapcsolódó NEÜ program [Programok] 
- kiküldés dátuma (EKR rögzítés ideje) pl: 2025.08.01
- felkészülési határidő (2025.08.08 or +7 nap)
- teljesítés határideje (2025.08.31 or +30 nap)
- státusz (pl: előkészítés alatt, megrendelve előkészítés, megrendelve teljesítés, teljesítve TIG, teljesítve kifizetve, lezárva, késedelemben, visszavonva, stb.)
- használt sablon [Sablonok]
- Megrendelés összege (HUF)
- Számlázott összeg
- Kifizetett összeg
- Megjegyzések mező

#### státusz-workflow:
	1. Előkészítés alatt (draft)
	2. Kiküldve partnernek (sent\_to\_partner)
	3. Partner által elfogadva (accepted\_by\_partner)
	4. Szakértők rögzítve (experts\_assigned)
	5. Dokumentumok feltöltve (documents\_uploaded)
	6. Felkészülési időszak (preparation\_phase)
	7. Teljesítés alatt (in\_progress)
	8. Teljesítve - TIG jóváhagyásra vár (completed\_pending\_approval)
	9. TIG által jóváhagyva (approved)
	10. Kifizetés alatt (payment\_in\_progress)
	11. Kifizetve (paid)
	12. Lezárva (closed)
	13. Visszavonva (cancelled)
	14. Késedelemben (delayed)
	15. Meghiusult (failed)

### Partnerek

- Név
- Egyedi azonosító
- Adószám
- Cégjegyzékszám
- Székhely címe
- Kapcsolattartó neve, elérhetősége
- Megjegyzések mező

### Felhasználók

- Név
- Email
- Telefonszám
- Jogosultsági csoportok
- aktív / nem aktív

### Szakértők 

- Név
- Email cím
- Telefonszám
- Szakterület
- Partner azonosító (melyik partnerhez tartozik)
- Bevont eseti megrendelések listája
- Feltöltött dokumentumok (CV, nyilatkozatok)
- Státusz (aktív/inaktív)
- Rögzítés dátuma

### NEÜ Programok adatköre

- Program kódja/azonosítója
- Program neve
- Program leírása
- Kezdési dátum
- Befejezési dátum
- Program státusza (előkészítés/futó/lezárt)
- Felelős szervezeti egység, személy
- Program keretösszege
- Kapcsolódó eseti megrendelések listája

### Sablonok adatköre 

- Sablon neve
- Leírás (kifejtése, hogy mikor használjuk)
- Létrehozás dátuma
- Utolsó módosítás dátuma
- Alapértelmezett mappastruktúra
- Alapértelmezett jogosultsági beállítások
- Használatban van-e (igen/nem)

### Sablonok tartalma

- Alapértelmezett mappastruktúra
- Dokumentum típusok listája (kötelező/opcionális)
- Jogosultsági mátrix
- Értesítési szabályok
- Határidő kalkulációs szabályok

### Mappastruktúra: 
lásd: [NEU_Folder_Structure.md](NEU_Folder_Structure.md)

## Értesítési rendszer

- Email értesítések státuszváltáskor
- Határidő figyelmeztetések
- Partner értesítések új megrendelésről

## Riportok és kimutatások

- Szerződés kihasználtság
- Partner teljesítmények
- Program költségek
- Határidő statisztikák

## Integráció pontok

### Adminisztrációs rendszer → SharePoint

- SharePoint mappastruktúra automatikus létrehozása sablon alapján
- SharePoint jogosultsági csoportok automatikus létrehozása és feltöltése
- Azure AD vendég felhasználók automatikus létrehozása külső partnerek számára
- Metadata mezők beállítása a dokumentum könyvtárakban
- Értesítési szabályok konfigurálása

### SharePoint → Adminisztrációs rendszer

- Dokumentum feltöltési események logolása
- Felhasználói aktivitás monitorozása statisztikákhoz
- Dokumentum státuszok visszaolvasása

### Email integráció

- Automatikus értesítések új megrendelésekről
- Határidő emlékeztetők
- Státusz változás értesítések

# Technikai megvalósítás
## Felhasználói nyelv

- **Microsoft környezete nyelvi beállítása**: magyar nyelvű környezet
- **Felhasználói felület nyelve**: magyar nyelvű legyen
- **Üzenetek, értesítések nyelve**: magyar nyelvű legyen

## Technológiai stack

### Frondend és Backend monostack Docker konténerben

- **Docker konténerizáció**: minden szükséges szolgáltatás és szerver egy konténerben fut.

### Backend (Adminisztrációs rendszer)

- **Nyelv/Framework**: [To be defined - e.g., .NET Core, Node.js]
- **Adatbázis**: [PostgreSQL]
- **API**: REST API vagy GraphQL
- **Authentication**: Azure AD integration

### SharePoint integráció

- **SharePoint verzió**: SharePoint Online (Office 365)
- **API**: SharePoint REST API v2 / Microsoft Graph API
- **Authentication**: OAuth 2.0 with Azure AD
- **Webhooks**: SharePoint webhooks for event notifications

## Adminisztrációs rendszer komponensei

- **Backend adatbázis**: Szerződések, partnerek, megrendelések metaadatai
- **SharePoint API integráció**: Automatikus mappa és jogosultság létrehozás, szinkronizálás
- **Ütemezett feladatok**: Státusz szinkronizáció, értesítések
- **Riport modul**: Adatok aggregálása és megjelenítése

## SharePoint konfiguráció

- **Document Library**: Hierarchikus mappastruktúra
- **Permission Groups**: Automatikusan generált AD csoportok
- **Metadata**: Szerződés és megrendelés azonosítók
- **Workflows**: Jóváhagyási folyamatok (opcionális)

## Adatszinkronizáció

- Az adminisztrációs rendszer az elsődleges adatforrás
- SharePoint irányú egyirányú szinkronizáció a struktúrákhoz
- SharePoint-ból visszaolvasás csak statisztikákhoz
- Valós idejű értesítések webhookok segítségével

## Adatáramlás példák

### Új megrendelés létrehozása

1. Admin rendszer → Adatbázis: Megrendelés metaadatok mentése
2. Admin rendszer → SharePoint API: Mappa létrehozás trigger
3. Admin rendszer → Azure AD: Vendég felhasználók létrehozása
4. Admin rendszer → Email service: Értesítések küldése
5. SharePoint → Admin rendszer webhook: Mappa létrehozás visszaigazolás

### Dokumentum feltöltés

1. Felhasználó → SharePoint: Fájl feltöltés
2. SharePoint → Admin rendszer webhook: Feltöltés esemény
3. Admin rendszer → Adatbázis: Esemény logolás
4. Admin rendszer → Email service: Értesítés az érintetteknek

## Hibakezelés és visszaállítás

### SharePoint szinkronizációs hibák

- Automatikus újrapróbálkozás 3x, exponenciális visszalépéssel
- Hibanapló és admin értesítés sikertelen műveletekről
- Manuális szinkronizáció lehetősége admin felületen

### Jogosultság-kezelési konfliktusok

- Jogosultság változások versioning és audit log
- Rollback lehetőség az előző állapotra
- Konfliktus esetén admin jóváhagyás szükséges

## Teljesítmény megfontolások

### Batch műveletek

- Tömeges felhasználó import: max 100 felhasználó/batch
- SharePoint mappa létrehozás: aszinkron, queue-based feldolgozás
- Riport generálás: háttérben futó scheduled jobs

### Cache stratégia

- Szerződés és partner adatok: 5 perces cache
- SharePoint struktúra metadata: 15 perces cache
- Felhasználói jogosultságok: 1 perces cache

## Biztonsági megfontolások

### Adatvédelem

- Személyes adatok titkosítása (GDPR compliance)
- Audit log minden admin műveletről

## Monitoring és támogatás

### Rendszer monitoring

- SharePoint API válaszidők
- Sikertelen szinkronizációk száma
- Felhasználói aktivitás statisztikák
- Storage használat trendje

### Alerting

- SharePoint kapcsolat megszakadás
- Jogosultság-kezelési hibák


# Fázisok és ütemezés

## Fázis 1: Alaprendszer (4-6 hét)
- Adatbázis séma implementáció
- CRUD műveletek szerződésekhez, partnerekhez
- Alapvető admin felület

## Fázis 2: SharePoint integráció (6-8 hét)  
- Graph API integráció
- Automatikus mappa létrehozás
- Jogosultság szinkronizáció

## Fázis 3: Külső felhasználók kezelése (3-4 hét)
- Azure AD B2C guest user management
- Email értesítések
- Partner portál alapok

## Fázis 4: Riportok és kimutatások (2-3 hét)
- Dashboard implementáció
- Export funkciók
- Scheduled reports
