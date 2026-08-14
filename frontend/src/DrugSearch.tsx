import { Search, SlidersHorizontal, Pill, X, AlertTriangle } from 'lucide-react';
import './DrugSearch.css';
import useStore from './store/UseMedSearch';

export default function DrugSearch() {
  const { query, setQuery, recommendations, isLoading, fetchRecommendations, error, currentMedications, addMedication, removeMedication } = useStore();

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    fetchRecommendations(query);
  };

  
  return (
    <div className="search-container animate-fade-in">
      <div className="search-header">
        <h2>Medication Knowledge Base</h2>
        <p>Search via Lexical & Elasticsearch engine</p>
      </div>

      <form onSubmit={handleSearch} className="search-bar-wrapper">
        <div className="search-input-group">
          <Search className="search-icon" size={20} />
          <input 
            type="text" 
            className="search-input" 
            placeholder="Search by drug name, symptoms, or category..." 
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>

        <div className="search-divider"></div>

        <button type="button" className="filter-btn">
          <SlidersHorizontal size={18} />
          <span>Filters</span>
        </button>
        
        <button type="submit" className="search-btn" disabled={isLoading}>
          {isLoading ? 'Searching...' : 'Search'}
        </button>
      </form>

      {currentMedications.length > 0 && (
        <div className="selected-meds-container">
          <span style={{fontSize: '0.875rem', color: 'var(--text-secondary)', marginRight: '0.5rem', alignSelf: 'center'}}>Selected:</span>
          {currentMedications.map(med => (
            <div key={med.med_name} className="selected-med">
              {med.med_name}
              <button type="button" onClick={() => removeMedication(med.med_name)} title={`Remove ${med}`}>
                <X size={14} />
              </button>
            </div>
          ))}
        </div>
      )}

      <div className="search-results">
        <div className="results-header">
          <span className="results-count">
            {recommendations.length} {recommendations.length === 1 ? 'result' : 'results'} found
          </span>
          <div className="results-sort">
            <span style={{color: 'var(--text-secondary)', fontSize: '0.875rem'}}>Sort by: Best Match</span>
          </div>
        </div>

        {error && (
          <div style={{color: 'red', padding: '1rem', background: '#ffebee', borderRadius: '8px', marginBottom: '1rem'}}>
            Error: {error}
          </div>
        )}

        {recommendations.length > 0 ? (
          <div className="results-grid">
            {recommendations.map((drug, index) => {
              const hasWarning = drug.interaction_warning !== undefined;
              const isSelected = currentMedications.includes(drug);

              return (
                <div key={index} className={`drug-card ${hasWarning ? 'warning' : ''}`}>
                  <div className="drug-card-header">
                    <div>
                      <h3 className="drug-name">{drug.med_name}</h3>
                      <span className="drug-category">{drug.disease_name}</span>
                    </div>
                    <span className="drug-badge">{drug.generic_name}</span>
                  </div>
                  
                  <p className="drug-description">{drug.drug_content}</p>

                  {hasWarning && (
                    <div className="warning-text">
                      <AlertTriangle size={16} style={{flexShrink: 0, marginTop: '2px'}} />
                      <span>{drug.interface_warning}</span>
                    </div>
                  )}
                  
                  <div className="drug-footer">
                    <div style={{display: 'flex', alignItems: 'center', gap: '4px'}}>
                      <Pill size={14} />
                      <span>Mfr: {drug.drug_manufacturer}</span>
                    </div>
                    <button 
                      className={`btn-select ${isSelected ? 'selected' : ''}`}
                      onClick={() => isSelected ? removeMedication(drug.med_name) : addMedication(drug)}
                    >
                      {isSelected ? 'Selected' : 'Select'}
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        ) : !isLoading ? (
          <div style={{textAlign: 'center', padding: '4rem 0', color: 'var(--text-secondary)'}}>
            <Pill size={48} style={{opacity: 0.2, marginBottom: '1rem', display: 'inline-block'}} />
            <h3>No medications found</h3>
            <p>Try adjusting your search query or filters.</p>
          </div>
        ) : null}
      </div>
    </div>
  );
}
