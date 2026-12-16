// QUIZ FACTORY - réglages du site
// Coller ici la configuration Firebase (Paramètres du projet > Vos applications > Configuration du SDK).
// Tant que ce bloc est vide, le site marche en mode local : chaque joueur ne voit que ses propres scores.
window.QF_CONFIG = {
  firebase: {
    apiKey: "AIzaSyDdc4wyZuC6BxoLnbd2GzD8fCKuozz6qMw",
    authDomain: "quiz-d652b.firebaseapp.com",
    projectId: "quiz-d652b",
    storageBucket: "quiz-d652b.firebasestorage.app",
    messagingSenderId: "612673517491",
    appId: "1:612673517491:web:c29dbbd5dab93f419c3dc6"
  },
  // Thèmes proposés au vote pour la prochaine vidéo (modifiable à chaque sondage)
  poll: { id: "2026-12-B", question: "Quel thème pour la prochaine vidéo ?", choices: ["L'espace", "Jeux vidéo rétro", "Cuisine du monde", "Sport extrême"] },
  siteUrl: "https://darkfullangel-cpu.github.io/quiz-factory/"
};
