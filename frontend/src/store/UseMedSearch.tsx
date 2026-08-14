import { getAuth } from '@firebase/auth';
import { create } from 'zustand';

export interface Medicine {
    med_name: string;
    disease_name: string;
    generic_name: string;
    drug_manufacturer: string;
    drug_content: string;
    clean_ingredients: string[],
    interface_warning?: string;
    interaction_warning?: string;
}

interface SearchState {
    query: string;
    currentMedications: Medicine[];
    recommendations: Medicine[];
    isLoading: boolean;
    error: string | null;
    setQuery: (newQuery: string) => void;
    addMedication: (med: Medicine) => void;
    removeMedication: (medName: string) => void;
    fetchRecommendations: (searchQuery: string) => Promise<void>;
}


const useStore = create<SearchState>((set, get) => ({
    query: '',
    currentMedications: [],
    recommendations: [],
    isLoading: false,
    error: null,
    setQuery: (newQuery) => set({ query: newQuery }),
    addMedication: (med) => {
        if (med.med_name.trim() && !get().currentMedications.some(m => m.med_name === med.med_name)) {
            set({ currentMedications: [...get().currentMedications, med]});
        }
    },
    removeMedication: (medName) => set({
        currentMedications: get().currentMedications.filter(med => med.med_name !== medName)
    }),
    fetchRecommendations: async (searchQuery) => {
        if (!searchQuery.trim()) return;

        set({ isLoading: true, query: searchQuery, error: null });

        try {
            const auth = getAuth();
            const user = auth.currentUser;
            const token = user ? await user.getIdToken() : null;

            const meds = get().currentMedications;
            const current_medications = meds.map(m => m.med_name);
            const current_ingredients = meds.flatMap(m => m.clean_ingredients || []);

            const headers: Record<string, string> = {
                'Content-type': 'application/json'
            };

            if (token) {
                headers['Authorization'] = `Beareer ${token}`;
            }

            const response = await fetch("/api/recommend", {
                method: "POST",
                headers: headers,
                body: JSON.stringify({ 
                    query: searchQuery, 
                    current_medications: current_medications, 
                    current_ingredients: current_ingredients,
                    top_k: 5 
                })
            });

            if (!response.ok) {
                throw new Error(`Server responsed with status ${response.status}`)
            }
            const data = await response.json();
            set({ recommendations: data.recommendation, isLoading: false});
        } catch (error) {
            console.error("Error fetching recommendations:", error);
            set({isLoading: false});
        }
    }
}))


export default useStore;