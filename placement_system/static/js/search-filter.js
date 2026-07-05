/**
 * Enhanced Search and Filter Functionality
 * Provides advanced search, filtering, and real-time updates
 */

class SearchFilterManager {
    constructor(options = {}) {
        this.container = options.container || document;
        this.searchInput = options.searchInput || this.container.querySelector('[data-search]');
        this.filterForm = options.filterForm || this.container.querySelector('[data-filters]');
        this.resultsContainer = options.resultsContainer || this.container.querySelector('[data-results]');
        this.apiEndpoint = options.apiEndpoint || '/api/search/jobs';
        this.debounceDelay = options.debounceDelay || 300;
        this.currentFilters = {};
        this.searchTimeout = null;
        
        this.init();
    }
    
    init() {
        if (this.searchInput) {
            this.searchInput.addEventListener('input', () => this.handleSearch());
            this.searchInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    e.preventDefault();
                    this.performSearch();
                }
            });
        }
        
        if (this.filterForm) {
            this.filterForm.addEventListener('change', () => this.handleFilterChange());
            this.filterForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.performSearch();
            });
        }
        
        // Initialize filter values from URL params
        this.loadFiltersFromURL();
    }
    
    loadFiltersFromURL() {
        const params = new URLSearchParams(window.location.search);
        
        if (params.get('q')) {
            if (this.searchInput) {
                this.searchInput.value = params.get('q');
            }
        }
        
        // Load other filters
        params.forEach((value, key) => {
            if (key !== 'q') {
                const input = this.filterForm?.querySelector(`[name="${key}"]`);
                if (input) {
                    if (input.type === 'checkbox') {
                        input.checked = true;
                    } else {
                        input.value = value;
                    }
                }
            }
        });
    }
    
    handleSearch() {
        clearTimeout(this.searchTimeout);
        this.searchTimeout = setTimeout(() => {
            this.performSearch();
        }, this.debounceDelay);
    }
    
    handleFilterChange() {
        this.performSearch();
    }
    
    getFilters() {
        const filters = {};
        
        // Get search query
        if (this.searchInput) {
            const query = this.searchInput.value.trim();
            if (query) {
                filters.q = query;
            }
        }
        
        // Get form filters
        if (this.filterForm) {
            const formData = new FormData(this.filterForm);
            for (const [key, value] of formData.entries()) {
                if (value && value !== 'all' && value !== '') {
                    filters[key] = value;
                }
            }
        }
        
        return filters;
    }
    
    async performSearch() {
        const filters = this.getFilters();
        this.currentFilters = filters;
        
        // Update URL without reload
        const params = new URLSearchParams(filters);
        window.history.pushState({}, '', `${window.location.pathname}?${params.toString()}`);
        
        // Show loading state
        this.showLoading();
        
        try {
            const response = await fetch(`${this.apiEndpoint}?${params.toString()}`);
            const data = await response.json();
            
            this.displayResults(data);
        } catch (error) {
            console.error('Search error:', error);
            this.showError('Failed to perform search. Please try again.');
        }
    }
    
    displayResults(data) {
        if (!this.resultsContainer) return;
        
        if (data.results && data.results.length > 0) {
            this.resultsContainer.innerHTML = this.renderResults(data.results);
            this.updateResultsCount(data.count || data.results.length);
        } else {
            this.resultsContainer.innerHTML = `
                <div class="alert alert-info">
                    <i class="bi bi-info-circle me-2"></i>
                    No results found. Try adjusting your search criteria.
                </div>
            `;
            this.updateResultsCount(0);
        }
    }
    
    renderResults(results) {
        // Override this method in subclasses for custom rendering
        return results.map(result => `<div>${JSON.stringify(result)}</div>`).join('');
    }
    
    updateResultsCount(count) {
        const countElement = this.container.querySelector('[data-results-count]');
        if (countElement) {
            countElement.textContent = count;
        }
    }
    
    showLoading() {
        if (this.resultsContainer) {
            this.resultsContainer.innerHTML = `
                <div class="text-center py-5">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                    <p class="mt-2 text-muted">Searching...</p>
                </div>
            `;
        }
    }
    
    showError(message) {
        if (this.resultsContainer) {
            this.resultsContainer.innerHTML = `
                <div class="alert alert-danger">
                    <i class="bi bi-exclamation-triangle me-2"></i>
                    ${message}
                </div>
            `;
        }
    }
    
    clearFilters() {
        if (this.searchInput) {
            this.searchInput.value = '';
        }
        
        if (this.filterForm) {
            this.filterForm.reset();
        }
        
        this.currentFilters = {};
        this.performSearch();
    }
}

// Job Search Manager
class JobSearchManager extends SearchFilterManager {
    renderResults(results) {
        if (results.length === 0) {
            return '<div class="alert alert-info">No jobs found.</div>';
        }
        
        return results.map(job => `
            <div class="card mb-3 shadow-sm">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-start mb-2">
                        <div>
                            <h5 class="card-title mb-1">${this.highlight(job.title, this.currentFilters.q)}</h5>
                            <p class="text-muted small mb-0">${job.company || 'Unknown Company'}</p>
                        </div>
                        <span class="badge bg-primary">${job.job_type || 'Full-time'}</span>
                    </div>
                    <div class="row g-2 mb-2">
                        <div class="col-auto">
                            <small class="text-muted">
                                <i class="bi bi-mortarboard"></i> Min CGPA: ${job.min_cgpa || 'N/A'}
                            </small>
                        </div>
                        <div class="col-auto">
                            <small class="text-muted">
                                <i class="bi bi-currency-rupee"></i> ${job.package_ctc || 'Not specified'}
                            </small>
                        </div>
                        <div class="col-auto">
                            <small class="text-muted">
                                <i class="bi bi-calendar"></i> ${this.formatDate(job.posted_at)}
                            </small>
                        </div>
                    </div>
                    ${job.required_skills ? `
                        <div class="mb-2">
                            <small class="text-muted">Skills: </small>
                            ${job.required_skills.split(',').slice(0, 5).map(skill => 
                                `<span class="badge bg-light text-dark me-1">${skill.trim()}</span>`
                            ).join('')}
                        </div>
                    ` : ''}
                    <a href="/student/jobs" class="btn btn-sm btn-primary">View Details</a>
                </div>
            </div>
        `).join('');
    }
    
    highlight(text, query) {
        if (!query || !text) return text;
        const regex = new RegExp(`(${query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi');
        return text.replace(regex, '<mark class="bg-warning text-dark">$1</mark>');
    }
    
    formatDate(dateString) {
        if (!dateString) return 'N/A';
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
    }
}

// Application Search Manager
class ApplicationSearchManager extends SearchFilterManager {
    renderResults(results) {
        if (results.length === 0) {
            return '<div class="alert alert-info">No applications found.</div>';
        }
        
        return `
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>Job Title</th>
                            <th>Student</th>
                            <th>Company</th>
                            <th>Status</th>
                            <th>Applied Date</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${results.map(app => `
                            <tr>
                                <td>${this.highlight(app.job_title || 'N/A', this.currentFilters.q)}</td>
                                <td>${app.student_name || 'N/A'}</td>
                                <td>${app.company_name || 'N/A'}</td>
                                <td><span class="badge bg-${this.getStatusColor(app.status)}">${app.status}</span></td>
                                <td>${this.formatDate(app.applied_at)}</td>
                                <td>
                                    <a href="#" class="btn btn-sm btn-outline-primary">View</a>
                                </td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        `;
    }
    
    getStatusColor(status) {
        const colors = {
            'applied': 'info',
            'shortlisted': 'warning',
            'selected': 'success',
            'rejected': 'danger'
        };
        return colors[status?.toLowerCase()] || 'secondary';
    }
    
    highlight(text, query) {
        if (!query || !text) return text;
        const regex = new RegExp(`(${query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi');
        return text.replace(regex, '<mark class="bg-warning text-dark">$1</mark>');
    }
    
    formatDate(dateString) {
        if (!dateString) return 'N/A';
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
    }
}

// Initialize search managers on page load
document.addEventListener('DOMContentLoaded', () => {
    // Job search
    const jobSearchContainer = document.querySelector('[data-job-search]');
    if (jobSearchContainer) {
        new JobSearchManager({
            container: jobSearchContainer,
            searchInput: jobSearchContainer.querySelector('[data-search]'),
            filterForm: jobSearchContainer.querySelector('[data-filters]'),
            resultsContainer: jobSearchContainer.querySelector('[data-results]'),
            apiEndpoint: '/api/search/jobs'
        });
    }
    
    // Application search
    const appSearchContainer = document.querySelector('[data-application-search]');
    if (appSearchContainer) {
        new ApplicationSearchManager({
            container: appSearchContainer,
            searchInput: appSearchContainer.querySelector('[data-search]'),
            filterForm: appSearchContainer.querySelector('[data-filters]'),
            resultsContainer: appSearchContainer.querySelector('[data-results]'),
            apiEndpoint: '/api/search/applications'
        });
    }
    
    // Global search suggestions enhancement
    const globalSearchInput = document.getElementById('globalSearch');
    if (globalSearchInput) {
        globalSearchInput.addEventListener('input', debounce(async (e) => {
            const query = e.target.value.trim();
            if (query.length < 2) return;
            
            try {
                const response = await fetch(`/api/search/suggestions?q=${encodeURIComponent(query)}`);
                const suggestions = await response.json();
                
                // Update suggestions dropdown (integrate with existing search.js)
                const container = document.querySelector('.list-group.position-absolute');
                if (container && suggestions.length > 0) {
                    container.innerHTML = suggestions.map(item => `
                        <a href="${item.url}" class="list-group-item list-group-item-action">
                            <strong>${item.title}</strong>
                            <div class="small text-muted">${item.subtitle}</div>
                        </a>
                    `).join('');
                    container.style.display = 'block';
                }
            } catch (error) {
                console.error('Search suggestions error:', error);
            }
        }, 300));
    }
});

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Export for use in other scripts
window.SearchFilterManager = SearchFilterManager;
window.JobSearchManager = JobSearchManager;
window.ApplicationSearchManager = ApplicationSearchManager;

