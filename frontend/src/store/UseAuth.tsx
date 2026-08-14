import { create } from "zustand";
import { 
  signInWithEmailAndPassword, 
  createUserWithEmailAndPassword, 
  signOut, 
  onAuthStateChanged,
  type User 
} from "firebase/auth";
import { auth } from "../firebase/firebase";

interface AuthState {
  user: User | null;
  isLoading: boolean;
  error: string | null;
  initialized: boolean;
  login: (email: string, password: string) => Promise<void>;
  signup: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  clearError: () => void;
}

const useAuth = create<AuthState>((set) => {
  // Initialize auth listener
  onAuthStateChanged(auth, (user) => {
    set({ user, initialized: true, isLoading: false });
  });

  return {
    user: null,
    isLoading: false,
    error: null,
    initialized: false,
    
    login: async (email, password) => {
      set({ isLoading: true, error: null });
      try {
        await signInWithEmailAndPassword(auth, email, password);
        // user will be set by onAuthStateChanged
      } catch (error) {
        const e = error as Error;
        set({ error: e.message || 'Failed to login', isLoading: false });
      }
    },
    
    signup: async (email, password) => {
      set({ isLoading: true, error: null });
      try {
        await createUserWithEmailAndPassword(auth, email, password);
        // user will be set by onAuthStateChanged
      } catch (error) {
        const e = error as Error;
        set({ error: e.message || 'Failed to sign up', isLoading: false });
      }
    },
    
    logout: async () => {
      set({ isLoading: true, error: null });
      try {
        await signOut(auth);
      } catch (error) {
        const e = error as Error;
        set({ error: e.message || 'Failed to logout', isLoading: false });
      }
    },
    
    clearError: () => set({ error: null })
  };
});

export default useAuth;