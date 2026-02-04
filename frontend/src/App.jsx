import React, { useState } from 'react';
import { LogIn, UserPlus, Briefcase, LayoutDashboard, Mail, Lock, User } from 'lucide-react';

function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [isRegistering, setIsRegistering] = useState(false); // Pour basculer entre Login et Register

  // --- ÉCRAN AUTHENTIFICATION (LOGIN / REGISTER) ---
  if (!isLoggedIn) {
    return (
      <div style={{ height: '100vh', display: 'flex', justifyContent: 'center', alignItems: 'center', backgroundColor: '#f3f4f6' }}>
        <div style={{ backgroundColor: 'white', padding: '40px', borderRadius: '20px', boxShadow: '0 10px 25px rgba(0,0,0,0.1)', width: '400px' }}>

          <div style={{ textAlign: 'center', marginBottom: '30px' }}>
            <h2 style={{ color: '#1e40af', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '10px' }}>
              {isRegistering ? <UserPlus /> : <LogIn />}
              {isRegistering ? "Créer un compte" : "Connexion"}
            </h2>
            <p style={{ color: '#6b7280' }}>Plateforme de Recrutement Intelligente</p>
          </div>

          <form onSubmit={(e) => { e.preventDefault(); setIsLoggedIn(true); }}>
            {isRegistering && (
              <div style={{ marginBottom: '15px' }}>
                <label style={{ display: 'block', marginBottom: '5px' }}>Nom complet</label>
                <div style={{ display: 'flex', alignItems: 'center', border: '1px solid #ddd', borderRadius: '8px', padding: '10px' }}>
                  <User size={18} color="#9ca3af" />
                  <input type="text" placeholder="Ahmed Ben Ali" style={{ border: 'none', outline: 'none', marginLeft: '10px', width: '100%' }} required />
                </div>
              </div>
            )}

            <div style={{ marginBottom: '15px' }}>
              <label style={{ display: 'block', marginBottom: '5px' }}>Email</label>
              <div style={{ display: 'flex', alignItems: 'center', border: '1px solid #ddd', borderRadius: '8px', padding: '10px' }}>
                <Mail size={18} color="#9ca3af" />
                <input type="email" placeholder="nom@entreprise.tn" style={{ border: 'none', outline: 'none', marginLeft: '10px', width: '100%' }} required />
              </div>
            </div>

            <div style={{ marginBottom: '20px' }}>
              <label style={{ display: 'block', marginBottom: '5px' }}>Mot de passe</label>
              <div style={{ display: 'flex', alignItems: 'center', border: '1px solid #ddd', borderRadius: '8px', padding: '10px' }}>
                <Lock size={18} color="#9ca3af" />
                <input type="password" placeholder="••••••••" style={{ border: 'none', outline: 'none', marginLeft: '10px', width: '100%' }} required />
              </div>
            </div>

            <button type="submit" style={{ width: '100%', padding: '12px', backgroundColor: '#2563eb', color: 'white', border: 'none', borderRadius: '8px', fontWeight: 'bold', cursor: 'pointer' }}>
              {isRegistering ? "S'inscrire" : "Se connecter"}
            </button>
          </form>

          <p style={{ textAlign: 'center', marginTop: '20px', fontSize: '0.9rem' }}>
            {isRegistering ? "Déjà un compte ?" : "Pas encore de compte ?"}
            <span
              onClick={() => setIsRegistering(!isRegistering)}
              style={{ color: '#2563eb', cursor: 'pointer', fontWeight: 'bold', marginLeft: '5px' }}
            >
              {isRegistering ? "Connectez-vous" : "Inscrivez-vous"}
            </span>
          </p>
        </div>
      </div>
    );
  }

  // --- LE RESTE DU CODE (DASHBOARD) RESTE LE MÊME ---
  return (
    <div style={{ display: 'flex', minHeight: '100vh' }}>
       {/* ... Sidebar et Main Content ... */}
    </div>
  );
}

export default App;