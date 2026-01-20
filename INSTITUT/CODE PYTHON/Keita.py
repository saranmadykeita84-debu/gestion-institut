import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import mysql.connector
import re

# Connexion à la base de données
def connecter():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Keita224",  # Remplace par ton mot de passe MySQL
        database="institut",
        auth_plugin="mysql_native_password"
    )


# Calcul de la moyenne pondérée des notes d'un étudiant
def calculer_moyenne(conn, id_etudiant):
    try:
        cursor = conn.cursor()
        
        # Récupérer les notes et les coefficients des évaluations de l'étudiant
        query = """
        SELECT E.NOTE, M.COEFF_MATIERE
        FROM EVALUATION E
        JOIN MATIERE M ON E.ID_MATIERE = M.ID_MATIERE
        WHERE E.ID_ETUDIANT = %s
        """
        cursor.execute(query, (id_etudiant,))
        resultats = cursor.fetchall()
        
        # Calcul de la moyenne pondérée
        total_notes = 0
        total_coefficients = 0
        for note, coeff in resultats:
            total_notes += note * coeff
            total_coefficients += coeff
        
        # Calcul de la moyenne pondérée
        moyenne = total_notes / total_coefficients if total_coefficients != 0 else 0
        return moyenne
    except Exception as e:
        raise Exception(f"Erreur lors du calcul de la moyenne : {str(e)}")

# Fonction qui s'exécute lors du clic sur le bouton "Calculer"
def calculer_moyenne_etudiant(conn):
    def afficher_moyenne():
        try:
            id_etudiant = int(entry_id.get())
            moyenne = calculer_moyenne(conn, id_etudiant)
            messagebox.showinfo("Moyenne", f"La moyenne de l'étudiant {id_etudiant} est : {moyenne:.2f}")
            fenetre.destroy()
        except ValueError:
            messagebox.showerror("Erreur", "L'ID de l'étudiant doit être un nombre entier.")
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    fenetre = tk.Toplevel()
    fenetre.title("Calcul de la moyenne")

    tk.Label(fenetre, text="ID Étudiant").grid(row=0, column=0)
    entry_id = tk.Entry(fenetre)
    entry_id.grid(row=0, column=1)

    tk.Button(fenetre, text="Calculer", command=afficher_moyenne).grid(row=1, column=1)

    
def afficher_salaire_employe(conn):
    def chercher_salaire():
        try:
            id_employe = int(entry_id.get())
            cursor = conn.cursor()
            cursor.execute("SELECT SALAIRE FROM EMPLOYE WHERE ID_EMPLOYE = %s", (id_employe,))
            salaire = cursor.fetchone()
            if salaire:
                messagebox.showinfo("Salaire", f"Salaire de l'employé {id_employe} : {salaire[0]} $")
            else:
                messagebox.showwarning("Introuvable", f"Aucun employé trouvé avec l'ID {id_employe}")
            fenetre.destroy()
        except ValueError:
            messagebox.showerror("Erreur", "L'ID de l'employé doit être un entier.")
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    fenetre = tk.Toplevel()
    fenetre.title("Salaire Employé")

    tk.Label(fenetre, text="ID Employé").grid(row=0, column=0)
    entry_id = tk.Entry(fenetre)
    entry_id.grid(row=0, column=1)

    tk.Button(fenetre, text="Afficher Salaire", command=chercher_salaire).grid(row=1, column=1)


def create_multiple_generic(conn, table, labels, columns, nb_lignes=5):
    def enregistrer():
        try:
            cursor = conn.cursor()
            data_to_insert = []

            for ligne in lignes_entries:
                row_values = []
                for entry in ligne:
                    val = entry.get()
                    row_values.append(val)
                if any(row_values):  # Ajouter si au moins un champ est rempli
                    data_to_insert.append(tuple(row_values))

            if not data_to_insert:
                messagebox.showwarning("Aucune donnée", "Veuillez remplir au moins une ligne.")
                return

            placeholders = ", ".join(["%s"] * len(columns))
            insert_query = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"
            cursor.executemany(insert_query, data_to_insert)
            conn.commit()
            messagebox.showinfo("Succès", f"{len(data_to_insert)} enregistrement(s) ajouté(s) à {table}.")
            fenetre_creation.destroy()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Erreur", str(e))

    fenetre_creation = tk.Toplevel()
    fenetre_creation.title(f"Ajouter plusieurs enregistrements à {table}")

    lignes_entries = []

    for ligne in range(nb_lignes):
        ligne_entries = []
        for col, label in enumerate(labels):
            if ligne == 0:
                tk.Label(fenetre_creation, text=label).grid(row=0, column=col)
            entry = tk.Entry(fenetre_creation, width=15)
            entry.grid(row=ligne+1, column=col)
            ligne_entries.append(entry)
        lignes_entries.append(ligne_entries)

    tk.Button(fenetre_creation, text="Enregistrer", command=enregistrer).grid(row=nb_lignes + 2, columnspan=len(labels), pady=10)


# Lire toutes les lignes d'une table
def read_generic(conn, table):
    try:
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {table}")
        resultats = cursor.fetchall()
        messagebox.showinfo(f"{table}", "\n".join(str(row) for row in resultats))
    except Exception as e:
        messagebox.showerror("Erreur", str(e))

# Modifier une ligne d'une table
def update_generic(conn, table, columns, id_column):
    def modifier():
        try:
            id_value = int(entry_id.get())
        except ValueError:
            messagebox.showerror("Erreur", "L'ID doit être un nombre entier.")
            return

        try:
            cursor = conn.cursor()
            values = [entry.get() for entry in entries]

            if not all(values):
                messagebox.showerror("Erreur", "Tous les champs doivent être remplis.")
                return

            query = f"UPDATE {table} SET {', '.join([f'{columns[i]} = %s' for i in range(len(columns))])} WHERE {id_column} = %s"
            cursor.execute(query, tuple(values + [id_value]))
            conn.commit()
            messagebox.showinfo("Succès", f"{table} mis à jour")
            fenetre_update.destroy()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Erreur", str(e))

    fenetre_update = tk.Toplevel()
    fenetre_update.title(f"Modifier un {table}")

    tk.Label(fenetre_update, text=f"ID {table}").grid(row=0, column=0)
    entry_id = tk.Entry(fenetre_update)
    entry_id.grid(row=0, column=1)

    entries = []
    for i, column in enumerate(columns):
        tk.Label(fenetre_update, text=column).grid(row=i+1, column=0)
        entry = tk.Entry(fenetre_update)
        entry.grid(row=i+1, column=1)
        entries.append(entry)

    tk.Button(fenetre_update, text="Mettre à jour", command=modifier).grid(row=len(columns)+1, column=1)

# Supprimer une ligne d'une table
def delete_generic(conn, table, id_column):
    def supprimer():
        try:
            id_value = int(entry_id.get())
        except ValueError:
            messagebox.showerror("Erreur", "L'ID doit être un nombre entier.")
            return

        try:
            cursor = conn.cursor()
            cursor.execute(f"DELETE FROM {table} WHERE {id_column} = %s", (id_value,))
            conn.commit()
            messagebox.showinfo("Succès", f"{table} supprimé")
            fenetre_delete.destroy()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Erreur", str(e))

    fenetre_delete = tk.Toplevel()
    fenetre_delete.title(f"Supprimer un {table}")

    tk.Label(fenetre_delete, text=f"ID {table}").grid(row=0, column=0)
    entry_id = tk.Entry(fenetre_delete)
    entry_id.grid(row=0, column=1)

    tk.Button(fenetre_delete, text="Supprimer", command=supprimer).grid(row=1, column=1)

# Gestion des actions par table
def gestion_table(conn, table):
    if table == "ETUDIANT":
        actions = [("Ajouter", lambda: create_multiple_generic(conn, "ETUDIANT",
                                                           ["Nom", "Prénom", "Date de naissance (YYYY-MM-DD)", "Email", "Ville", "Téléphone", "Sexe", "ID Département"],
                                                           ["NOM_ETUDIANT", "PRENOM_ETUDIANT", "DATE_NAISSANCE", "EMAIL", "VILLE", "TELEPHONE", "SEXE", "ID_DEPARTEMENT"],
                                                           nb_lignes=5)),
               ("Afficher", lambda: read_generic(conn, "ETUDIANT")),
               ("Modifier", lambda: update_generic(conn, "ETUDIANT",
                                                   ["NOM_ETUDIANT", "PRENOM_ETUDIANT", "DATE_NAISSANCE", "EMAIL", "VILLE", "TELEPHONE", "SEXE", "ID_DEPARTEMENT"],
                                                   "ID_ETUDIANT")),
               ("Supprimer", lambda: delete_generic(conn, "ETUDIANT", "ID_ETUDIANT")),
               ("Calculer Moyenne", lambda: calculer_moyenne_etudiant(conn))]


    elif table == "EMPLOYE":
        actions = [("Ajouter", lambda: create_multiple_generic(conn, "EMPLOYE",
                                                  ["Nom", "Prénom", "Poste", "Salaire", "ID Département", "Email"],
                                                  ["NOM_EMPLOYE", "PRENOM_EMPLOYE", "POSTE", "SALAIRE", "ID_DEPARTEMENT", "EMAIL"], nb_lignes=5)),
              
               ("Afficher", lambda: read_generic(conn, "EMPLOYE")),
               ("Modifier", lambda: update_generic(conn, "EMPLOYE",
                                                   ["NOM_EMPLOYE", "PRENOM_EMPLOYE", "POSTE", "SALAIRE", "ID_DEPARTEMENT", "EMAIL"],
                                                   "ID_EMPLOYE")),
               ("Supprimer", lambda: delete_generic(conn, "EMPLOYE", "ID_EMPLOYE")),
               ("Afficher Salaire", lambda: afficher_salaire_employe(conn))]



    elif table == "MATIERE":
        actions = [("Ajouter", lambda: create_multiple_generic(conn, "MATIERE",
                                                  ["Libelle", "coefficient", "id departement", "id employe", "id etudiant"],
                                                  ["LIBELLE_MATIERE", "COEFF_MATIERE", "ID_DEPARTEMENT", "ID_EMPLOYE", "ID_ETUDIANT"], nb_lignes=5)),
              
               ("Afficher", lambda: read_generic(conn, "MATIERE")),
               ("Modifier", lambda: update_generic(conn, "MATIERE",
                                                   ["LIBELLE_MATIERE", "COEFF_MATIERE", "ID_DEPARTEMENT", "ID_EMPLOYE", "ID_ETUDIANT"],
                                                   "ID_MATIERE")),
               ("Supprimer", lambda: delete_generic(conn, "MATIERE", "ID_MATIERE"))]



    elif table == "DEPARTEMENT":
        actions = [("Ajouter", lambda: create_multiple_generic(conn, "DEPARTEMENT", ["Nom"], ["NOM_DEPARTEMENT"], nb_lignes=5)),
            
               ("Afficher", lambda: read_generic(conn, "DEPARTEMENT")),
               ("Modifier", lambda: update_generic(conn, "DEPARTEMENT", ["NOM_DEPARTEMENT"], "ID_DEPARTEMENT")),
               ("Supprimer", lambda: delete_generic(conn, "DEPARTEMENT", "ID_DEPARTEMENT"))]



    elif table == "EVALUATION":
        actions = [("Ajouter", lambda: create_multiple_generic(conn, "EVALUATION",
                                                  ["Note", "ID Étudiant", "ID Matière","date evaluation"],
                                                  ["NOTE", "ID_ETUDIANT", "ID_MATIERE","DATE_EVALUATION"], nb_lignes=5)),
            
               ("Afficher", lambda: read_generic(conn, "EVALUATION")),
               ("Modifier", lambda: update_generic(conn, "EVALUATION",
                                                   ["NOTE", "ID_ETUDIANT", "ID_MATIERE","DATE_EVALUATION"],
                                                   "ID_EVALUATION")),
               ("Supprimer", lambda: delete_generic(conn, "EVALUATION", "ID_EVALUATION"))]


        

    fenetre_actions = tk.Toplevel()
    fenetre_actions.title(f"Actions pour {table}")
    for label, action in actions:
        tk.Button(fenetre_actions, text=label, command=action).pack(pady=10)


# Interface principale
def lancer_interface(conn):
    root = tk.Tk()
    root.title("Application de gestion d'institut")
    root.geometry("500x600")
    # Image de fond
    try:
        img = Image.open("rachid.jpg").resize((1900, 1090))
        bg = ImageTk.PhotoImage(img)
        bg_label = tk.Label(root, image=bg)
        bg_label.place(relwidth=1, relheight=1)
    except:
   
       root.configure(bg="#f0f4f7")

    tk.Label(
        root,
        text="🎓 Application de gestion d'institut 🎓",
        font=("Arial", 18),
        bg="#f0f4f7",
        fg="black"
    ).pack(pady=110)

    tk.Label(root, text="Sélectionnez une table à gérer :").pack(pady=10)

    tables = ["ETUDIANT", "EMPLOYE", "MATIERE", "DEPARTEMENT", "EVALUATION"]
    selected_table = tk.StringVar()
    selected_table.set(tables[0])

    menu = tk.OptionMenu(root, selected_table, *tables)
    menu.pack(pady=5)

    tk.Button(root, text="Gérer", command=lambda: gestion_table(conn, selected_table.get())).pack(pady=10)

    root.mainloop()

if __name__ == "__main__":
    connection = connecter()
    lancer_interface(connection)
