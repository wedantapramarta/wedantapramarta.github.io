"""Region for each country name used in charts 2, 5 and 6.
Southeast Asia = ASEAN members and Timor-Leste. Rest of Asia = East, South and Central Asia.
Pacific = Australia, New Zealand and the Pacific islands. Europe includes Türkiye, Russia and the Caucasus."""
SOUTHEAST_ASIA = ["Brunei Darussalam", "Cambodia", "Indonesia", "Laos", "Malaysia", "Myanmar", "Philippines", "Singapore",
                  "Thailand", "Timor-Leste", "Vietnam"]
REST_OF_ASIA = ["Afghanistan", "Bangladesh", "Bhutan", "China", "Hong Kong", "India", "Japan", "Kazakhstan", "Korea",
                "Kyrgyz Republic", "Macao", "Maldives", "Mongolia", "Nepal", "Pakistan", "Sri Lanka", "Taiwan", "Tajikistan",
                "Turkmenistan", "Uzbekistan"]
PACIFIC = ["Australia", "Fiji", "Kiribati", "Marshall Islands", "Micronesia", "Nauru", "New Zealand", "Palau",
           "Papua New Guinea", "Samoa", "Solomon Islands", "Tonga", "Tuvalu", "Vanuatu"]
EUROPE = ["Albania", "Andorra", "Armenia", "Austria", "Azerbaijan", "Belarus", "Belgium", "Bosnia and Herzegovina",
          "Bulgaria", "Croatia", "Cyprus", "Czech Republic", "Denmark", "Estonia", "Finland", "France", "Georgia",
          "Germany", "Greece", "Hungary", "Iceland", "Ireland", "Italy", "Kosovo", "Latvia", "Liechtenstein", "Lithuania",
          "Luxembourg", "Malta", "Moldova", "Montenegro", "Netherlands", "North Macedonia", "Norway", "Poland", "Portugal",
          "Romania", "Russia", "San Marino", "Serbia", "Slovak Republic", "Slovenia", "Spain", "Sweden", "Switzerland",
          "Türkiye", "Ukraine", "United Kingdom"]
LATAM = ["Antigua and Barbuda", "Argentina", "Aruba", "Bahamas", "Barbados", "Belize", "Bolivia", "Brazil", "Chile",
         "Colombia", "Costa Rica", "Dominica", "Dominican Republic", "Ecuador", "El Salvador", "Grenada", "Guatemala",
         "Guyana", "Haiti", "Honduras", "Jamaica", "Mexico", "Nicaragua", "Panama", "Paraguay", "Peru",
         "St. Kitts and Nevis", "St. Lucia", "St. Vincent and the Grenadines", "Suriname", "Trinidad and Tobago",
         "Uruguay", "Venezuela"]
MENA = ["Algeria", "Bahrain", "Djibouti", "Egypt", "Iran", "Iraq", "Israel", "Jordan", "Kuwait", "Lebanon", "Libya",
        "Morocco", "Oman", "Qatar", "Saudi Arabia", "Syria", "Tunisia", "United Arab Emirates", "West Bank and Gaza", "Yemen"]
AFRICA = ["Angola", "Benin", "Botswana", "Burkina Faso", "Burundi", "Cabo Verde", "Cameroon", "Central African Republic",
          "Chad", "Comoros", "Congo", "Côte d'Ivoire", "DR Congo", "Equatorial Guinea", "Eritrea", "Eswatini", "Ethiopia",
          "Gabon", "Gambia", "Ghana", "Guinea", "Guinea-Bissau", "Kenya", "Lesotho", "Liberia", "Madagascar", "Malawi",
          "Mali", "Mauritania", "Mauritius", "Mozambique", "Namibia", "Niger", "Nigeria", "Rwanda", "São Tomé and Príncipe",
          "Senegal", "Seychelles", "Sierra Leone", "Somalia", "South Africa", "South Sudan", "Sudan", "Tanzania", "Togo",
          "Uganda", "Zambia", "Zimbabwe"]
NORTH_AMERICA = ["Canada", "United States"]
REGIONS = {"Southeast Asia": SOUTHEAST_ASIA, "Rest of Asia": REST_OF_ASIA, "Pacific": PACIFIC, "Europe": EUROPE,
           "Latin America and Caribbean": LATAM, "Middle East and North Africa": MENA, "Sub-Saharan Africa": AFRICA,
           "North America": NORTH_AMERICA}
REGION_OF = {c: r for r, cs in REGIONS.items() for c in cs}
ALIASES = {"Lao People's Democratic Republic": "Laos", "Lao PDR": "Laos", "Naoero": "Nauru"}

def region(name):
    name = ALIASES.get(name, name)
    if name not in REGION_OF:
        raise KeyError(f"No region for {name!r}: add it to regions.py")
    return REGION_OF[name]


# Four broad groups used by charts 2 and 5
BROAD = {"Southeast Asia": "Asia and Pacific", "Rest of Asia": "Asia and Pacific", "Pacific": "Asia and Pacific",
         "Europe": "Europe", "Latin America and Caribbean": "Latin America and Caribbean",
         "Middle East and North Africa": "Middle East and Africa", "Sub-Saharan Africa": "Middle East and Africa",
         "North America": "North America"}

def broad_region(name):
    return BROAD[region(name)]
