from flask import Flask, render_template, request, redirect, session
import os

app = Flask(__name__)
app.secret_key = "cheie_super_secreta_licenta" 

PAROLA_ADMIN = "secretariat123" 

def citeste_orar():
    orar = []
    if os.path.exists("orar.txt"):
        with open("orar.txt", "r", encoding="utf-8") as fisier:
            for linie in fisier:
                parti = linie.strip().split(',')
                if len(parti) == 6:
                    orar.append({
                        'zi': parti[0], 'ora': parti[1], 
                        'profesor': parti[2], 'materie': parti[3],
                        'tip': parti[4], 'grupa': parti[5]
                    })
    return orar

def construieste_grila(orar_lista, grupa_cautata):
    zile = ["Luni", "Marti", "Miercuri", "Joi", "Vineri"]
    ore = ["08:00-10:00", "10:00-12:00", "12:00-14:00", "14:00-16:00"]
    
    grila = {}
    for ora in ore:
        grila[ora] = {}
        for zi in zile:
            grila[ora][zi] = None
            
    for curs in orar_lista:
        if curs['grupa'] == str(grupa_cautata) or curs['tip'] == 'curs':
            if curs['ora'] in grila and curs['zi'] in grila[curs['ora']]:
                grila[curs['ora']][curs['zi']] = curs
            
    return zile, ore, grila

@app.route('/login', methods=['GET', 'POST'])
def login():
    eroare = None
    if request.method == 'POST':
        parola_introdusa = request.form.get('parola')
        if parola_introdusa == PAROLA_ADMIN:
            session['logat'] = True 
            return redirect('/')
        else:
            eroare = "Parola incorecta! Incearca din nou."
    return render_template('login.html', eroare=eroare)

@app.route('/logout')
def logout():
    session.pop('logat', None) 
    return redirect('/login')

@app.route('/')
def index():
    if 'logat' not in session:
        return redirect('/login') 
    orarul_meu = citeste_orar()
    return render_template('index.html', date_orar=orarul_meu)

@app.route('/adauga', methods=['POST'])
def adauga():
    if 'logat' not in session:
        return redirect('/login')
        
    ziua = request.form.get('ziua')
    ora = request.form.get('ora')
    prof = request.form.get('profesor')
    mat = request.form.get('materie')
    tip = request.form.get('tip')
    grupa = request.form.get('grupa')
    
    orar_curent = citeste_orar()
    
    for c in orar_curent:
        if c['zi'] == ziua and c['ora'] == ora:
            if c['tip'] == 'curs':
                mesaj = f"Este deja un curs de {c['materie']} pus la ora aia!"
                return render_template('index.html', date_orar=orar_curent, eroare=mesaj)
            if tip == 'curs':
                mesaj = f"Nu poti pune curs! Grupa {c['grupa']} are deja un seminar cu {c['profesor']}."
                return render_template('index.html', date_orar=orar_curent, eroare=mesaj)
            if c['tip'] == 'seminar' and tip == 'seminar' and c['grupa'] == grupa:
                mesaj = f"Grupa {grupa} are deja seminar la ora aia!"
                return render_template('index.html', date_orar=orar_curent, eroare=mesaj)
            if c['profesor'].strip().lower() == prof.strip().lower():
                mesaj = f"Profesorul {c['profesor']} este deja programat sa predea la o altă grupă la ora respectivă!"
                return render_template('index.html', date_orar=orar_curent, eroare=mesaj)

    with open("orar.txt", "a", encoding="utf-8") as fisier:
        fisier.write(f"{ziua},{ora},{prof},{mat},{tip},{grupa}\n")
    return redirect('/')

@app.route('/sterge/<int:id_curs>', methods=['POST'])
def sterge(id_curs):
    if 'logat' not in session:
        return redirect('/login')
        
    if os.path.exists("orar.txt"):
        with open("orar.txt", "r", encoding="utf-8") as fisier:
            linii = fisier.readlines() 
        if 0 <= id_curs < len(linii):
            del linii[id_curs] 
        with open("orar.txt", "w", encoding="utf-8") as fisier:
            fisier.writelines(linii)
    return redirect('/')

@app.route('/orar')
def afiseaza_orar():
    grupa_selectata = request.args.get('grupa', '1') 
    orarul_meu = citeste_orar()
    zile, ore, grila_ordonata = construieste_grila(orarul_meu, grupa_selectata)
    return render_template('orar.html', zile=zile, ore=ore, grila=grila_ordonata, grupa_curenta=grupa_selectata)

if __name__ == '__main__':
    app.run(debug=True)