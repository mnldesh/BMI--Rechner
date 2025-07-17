def berechne_bmi(gewicht, groesse):
    bmi = gewicht / (groesse ** 2)
    return round(bmi, 2)

def bewerte_bmi(bmi):
    if bmi < 18.5:
        return "Untergewicht"
    elif bmi < 25:
        return "Normalgewicht"
    elif bmi < 30:
        return "Übergewicht"
    else:
        return "Adipositas"

gewicht = float(input("Gib dein Gewicht in kg ein: "))
groesse = float(input("Gib deine Körpergröße in Metern ein: "))

bmi = berechne_bmi(gewicht, groesse)
bewertung = bewerte_bmi(bmi)

print(f"Dein BMI beträgt {bmi} – {bewertung}")
