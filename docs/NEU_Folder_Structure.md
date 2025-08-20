# NEÜ SharePoint Dokumentumtár - Teljes Mappastruktúra

## Főstruktúra Áttekintés

```
📁 NEU_Szerzodesek_25
│
├── 📁 00_BELSO_NEU_ONLY (csak NEÜ hozzáférés)
├── 📁 25_001_Szakertes
├── 📁 [rövid_év]_[sorszám]_[téma]
└── 📁 25_021_Szoftverfejlesztes
```

## Részletes Mappastruktúra

### 1. NEÜ Belső Mappák

```
📁 00_BELSO_NEU_ONLY (csak NEÜ hozzáférés)
│
├── 📁 01_Kimutatasok
│   ├── 📁 Heti_Jelentesek
│   │   ├── 25_W01_Heti_Jelentes.xlsx
│   │   ├── 25_W02_Heti_Jelentes.xlsx
│   │   └── ...
│   │
│   ├── 📁 Cegenkenti_Kimutatasok
│   │   ├── ACME_Corp_25Q1_Kimutatas.xlsx
│   │   ├── TechGlobal_25Q1_Kimutatas.xlsx
│   │   └── Innovation_Systems_25Q1_Kimutatas.xlsx
│   │
│   └── 📁 Szerzodesenkent_Kimutatasok
│       ├── 25_001_25Q1_Osszesito.xlsx
│       ├── 25_001_25Q2_Osszesito.xlsx
│       └── 25_002__25Q1_Osszesito.xlsx
│
└── 📁 02_Sablonok
    ├── S01_Feladat_Megkezdes_Engedelyezes.docx
    ├── S02_Eseti_Megrendelo.docx
    ├── S03_TIG_Teljesitesigazolas.docx
    ├── S04_Osszeférhetetlensegi_Nyilatkozat_Vallalkozo.docx
    ├── S05_Titoktartasi_Nyilatkozat_Szakerto.docx
    ├── S06_Szakerto_Engedelyezes_Tajekoztato.docx
    ├── S07_Szakerto_Csere_Kerelem.docx
    ├── S08_Kotber_Ertesito.docx
    └── S09_Szakerto_Kivonas_Bevonas.docx
```

### 2. Szerződés Mappák (Példa: 25_001_Szakertes)

```
📁 25_001_Szakertes
│
├── 📁 00_KOZOS_SABLONOK (minden partner cég látja, ha több szerződő fél van)
│   ├── Szakertok_Elerhetosege_SABLON.xlsx
│   ├── Ajanlattevo_Nyilatkozat_Oktatas_SABLON.docx
│   ├── Eseti_Megrendeles_Visszaigazolas_SABLON.docx
│   └── Szakerto_Csere_Kezdemenyezes_SABLON.docx
│
├── 📁 CEG_01_ACME_Corp (csak ACME + NEÜ látja)
│   ├── 📁 EM_25_001_250115
│   ├── 📁 EM_25_002_250220
│   └── 📁 EM_25_003_250301
│
├── 📁 CEG_02_TechGlobal_Ltd
│   └── 📁 EM_25_004_250115
│
└── 📁 CEG_03_Innovation_Systems
    └── 📁 EM_25_005_250115
```

### 3. Eseti Megrendelő Mappa Struktúra

```
📁 25_001_E001_250801
│
├── 📁 01_Szakertok
│   ├── 📁 Aktiv_Szakertok
│   │   ├── 📁 CV_Oneletrajzok
│   │   │   ├── Kovacs_Janos_CV_250101.pdf
│   │   │   ├── Nagy_Maria_CV_250101.pdf
│   │   │   └── Szabo_Peter_CV_250101.pdf
│   │   │
│   │   ├── 📁 Nyilatkozatok
│   │   │   ├── Kovacs_J_Titoktartas_250115.pdf
│   │   │   ├── Kovacs_J_Osszeférh_250115.pdf
│   │   │   ├── Nagy_M_Titoktartas_250115.pdf
│   │   │   ├── Nagy_M_Osszeférh_250115.pdf
│   │   │   ├── Szabo_P_Titoktartas_250115.pdf
│   │   │   └── Szabo_P_Osszeférh_250115.pdf
│   │   │
│   │   └── Szakertok_Elerhetosege_25_001_E001.xlsx
│   │
│   ├── 📁 Kivont_Szakertok
│   │   └── 📁 Kiss_Peter_250201
│   │       ├── Kivonasi_Indoklas.docx
│   │       ├── Kiss_P_CV.pdf
│   │       └── Archiv_Dokumentumok.zip
│   │
│   └── 📁 Uj_Bevont_Szakertok
│       └── 📁 Toth_Eva_250205
│           ├── Toth_Eva_CV_250205.pdf
│           ├── Toth_E_Titoktartas_250205.pdf
│           └── Toth_E_Osszeférh_250205.pdf
│
├── 📁 02_Megrendeles_Dokumentumok
│   ├── 25_001_E001_Megrendelo.pdf (csak NEÜ töltheti fel)
│   ├── 25_001_E001_Visszaigazolas.pdf
│   ├── Ajanlattevo_Megfelelosegi_Nyilatkozat.pdf
│   └── Szakertok_Bevonasi_Nyilatkozat.pdf
│
├── 📁 03_Utmutatok_Anyagok (NEÜ tölti, szakértők is látják)
│   ├── Feladatleiras_25_001_E001.pdf
│   ├── GYIK_v2.0.pdf
│   ├── Munkaterv_25_001_E001.xlsx
│   │
│   ├── 📁 Oktatasi_Videok
│   │   ├── 01_Bevezeto_Video.mp4
│   │   ├── 02_Rendszer_Hasznalat.mp4
│   │   └── 03_Eredmenytermek_Feltoltes.mp4
│   │
│   └── 📁 Segedanyagok
│       ├── Utmutato_Szakertoknek.pdf
│       ├── Sablon_Tanulmany.docx
│       └── Mintadokumentumok.zip
│
├── 📁 04_EREDMENYTERMEKEK
│   ├── 📁 Aktiv_Verzio (teljesítési határidőig írható)
│   │   ├── 25_001_E001_Tanulmany_v2.3_250815.docx
│   │   ├── 25_001_E001_Elemzes_v1.5_250815.xlsx
│   │   ├── 25_001_E001_Prezentacio_v1.0_250815.pptx
│   │   └── _VERZIO_NAPLO.xlsx
│   │
│   ├── 📁 Korabbi_Verziok (automatikus archiválás)
│   │   ├── 📁 25_001_E001_Tanulmany
│   │   │   ├── 25_001_E001_Tanulmany_v2.2_250214.docx
│   │   │   ├── 25_001_E001_Tanulmany_v2.1_250213.docx
│   │   │   ├── 25_001_E001_Tanulmany_v2.0_250212.docx
│   │   │   └── 25_001_E001_Tanulmany_v1.0_250210.docx
│   │   │
│   │   └── 📁 25_001_E001_Elemzes
│   │       ├── 25_001_E001_Elemzes_v1.4_250214.xlsx
│   │       └── 25_001_E001_Elemzes_v1.0_250210.xlsx
│   │
│   ├── 📁 NEU_Ellenorzes (NEÜ feltölti)
│   │   ├── QA_Checklist_25_001_E001.xlsx
│   │   ├── Hibajelentes_001_250816.pdf
│   │   ├── Javitasi_Igenyek.docx
│   │   └── Minosegellenorzesi_Jegyzokonyv.pdf
│   │
│   ├── 📁 Vegleges_Elfogadott (zárolva)
│   │   ├── ✅ 25_001_E001_Tanulmany_FINAL_250820.pdf
│   │   ├── ✅ 25_001_E001_Elemzes_FINAL_250820.pdf
│   │   ├── ✅ 25_001_E001_Prezentacio_FINAL_250820.pdf
│   │   └── ELFOGADASI_JEGYZOKONYV_250820.pdf
│   │
│   └── 📁 Javitasok (CR alapján)
│       ├── 📁 CR_25_001_Javitas
│       │   ├── 25_001_E001_Tanulmany_JAVITOTT_v1_250825.docx
│       │   ├── Javitasi_Indoklas.pdf
│       │   └── CR_25_001_Jovahagyas.pdf
│       │
│       └── 📁 CR_25_002_Potlas
│           ├── 25_001_E001_Elemzes_POTOLT_250828.xlsx
│           └── Hianypotlasi_Jegyzokonyv.pdf
│
└── 📁 05_Teljesites_Igazolas
    ├── 📁 Kotber_Kimutatasok
    │   ├── Hibak_Osszesito_25_001_E001.xlsx
    │   ├── Kotber_Szamitas_25_001_E001.xlsx
    │   └── Kotber_Jegyzokonyv_25_001_E001.pdf
    │
    ├── TIG_25_001_E001_250830.pdf
    │
    └── 📁 Reszteljesitesek
        ├── Resztelj_25_001_E001_01_250801.pdf
        ├── Resztelj_25_001_E001_02_250815.pdf
        └── Vegteljesites_25_001_E001_250830.pdf
```

## Fájlnév Konvenciók

### Szakértői Dokumentumok
```
[Vezeteknev]_[Keresztnev]_[Tipus]_[YYMMDD].pdf

Példák:
Kovacs_Janos_CV_250101.pdf
Kovacs_J_Titoktartas_250115.pdf
```

### Eredménytermékek
```
[Szerzodes(YY_Sorszam)]_[Eseti_Megrendeles(Szam)]_[XXX]_[Megnevezes]_v[X.X]_[YYMMDD].[ext]

Példák:
25_001_E001_Tanulmany_v2.3_250215.docx
25_058_E023_Elemzes_v1.5_250215.xlsx
```

### Jelentések és Kimutatások
```
[Tipus]_[Azonosito]_[Idoszak].xlsx

Példák:
Heti_Jelentes_25_W01.xlsx
ACME_Corp_25Q1_Kimutatas.xlsx
```

### Change Request (CR) Dokumentumok
```
CR_[YYYY]_[XXX]_[Tipus].[ext]

Példák:
CR_25_001_Kerelem.pdf
CR_25_001_Jovahagyas.pdf
```

## Automatizálási Szabályok

### Verziókezelés
- Minden mentés → új verzió
- Max 10 verzió tárolása
- Régebbiek → archív zip


## Archiválási Szabályok

### Rövid távú (90 nap)
- Aktív munkamappák
- Folyamatban lévő Eseti Megrendelések
- Függő CR-ek

### Középtávú (1 év)
- Lezárt Eseti Megrendelések
- Teljesített projektek
- QA dokumentáció

### Hosszú távú (7 év)
- TIG dokumentumok
- Szerződéses dokumentumok
- Audit log
- Kötbér dokumentáció