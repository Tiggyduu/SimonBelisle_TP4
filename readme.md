Travail pratique #4 (27%) - Travail Finale

Objectif

Concevoir un outil Python pour Maya de votre choix. Il est suggéré que votre outil s’adresse à l’un des
personas suivants: modélisateurs, animateurs ou gestionnaire de production. Ce travail vise à réunir les
notions vues durant la session : PySide6, maya.cmds, organisation du code en plusieurs fichiers,
interface réactive et support du CTRL+Z. L'outil doit être livré sous la forme d'un module Maya (.mod +
code dans un folder) sur Github. Pour vous aider dans la réalisation de votre module, référez-vous à
l'exemple suivant :

https://github.com/mathgrondin/cuber


Consignes

• Concevoir un outil utile et validé par l’enseignant en classe

• Le projet doit contenir au minimum 300 lignes de code (les commentaires, les lignes vides ou le
code inutile ne comptent pas), réparties dans au moins 3 fichiers ayant chacun une
responsabilité distincte. (ex: main, UI, maya cmds)

• Livrer l'outil sous la forme d'un module Maya sur Github. Fiez-vous à l’exemple fourni (cuber).

• Créer l'interface avec PySide6 et y inclure au minimum 5 éléments permettant de contrôler
l'outil (case à cocher, curseur, liste déroulante, champ numérique, bouton, etc.).

• La fenêtre doit rester au-dessus de Maya (always on top) et l'outil doit être réactif autant que
possible : il réagit en direct aux changements dans l'interface et dans la scène.

• Prendre en charge la commande CTRL+Z.

• Gérer les erreurs (sélection vide, données invalides, etc.) à l'aide de QMessageBox, sans erreur
Python.

• Suivre les standards de programmation vus en classe (conventions de noms).

• Utiliser GitHub pour versionner le projet.

• Présenter l'outil devant la classe lors d'une présentation orale de 4 minutes maximum, incluant
une démonstration.


Remise

Le lien GitHub du projet (incluant le README) devra être remis sur Moodle avant la date limite indiquée
dans les consignes de remise sur Moodle. La présentation orale se déroule lors de la date indiquée par
l'enseignant.