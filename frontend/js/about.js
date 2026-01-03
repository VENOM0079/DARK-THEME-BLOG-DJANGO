// About Page Styles and JavaScript

const style = document.createElement('style');
style.textContent = `
    .about-hero {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 5rem 0;
        text-align: center;
        color: white;
    }
    
    .about-hero h1 {
        font-size: 3.5rem;
        margin-bottom: 1rem;
    }
    
    .hero-subtitle {
        font-size: 1.5rem;
        opacity: 0.9;
    }
    
    .about-section {
        padding: 4rem 0;
    }
    
    .about-content {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 4rem;
        align-items: center;
    }
    
    .about-text h2 {
        font-size: 2.5rem;
        margin-bottom: 1.5rem;
    }
    
    .about-text p {
        font-size: 1.125rem;
        line-height: 1.8;
        color: var(--text-secondary);
        margin-bottom: 1rem;
    }
    
    .about-stats {
        display: grid;
        gap: 1.5rem;
    }
    
    .stat-card {
        background: var(--bg-primary);
        padding: 2rem;
        border-radius: var(--radius-lg);
        text-align: center;
        border: 1px solid var(--border);
        box-shadow: 0 2px 8px var(--shadow);
    }
    
    .stat-value {
        font-size: 3rem;
        font-weight: 800;
        background: linear-gradient(135deg, var(--primary), var(--secondary));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .stat-label {
        font-size: 1rem;
        color: var(--text-secondary);
        font-weight: 500;
    }
    
    .features-section {
        background: var(--bg-secondary);
        padding: 4rem 0;
    }
    
    .features-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
        gap: 2rem;
    }
    
    .feature-card {
        background: var(--bg-primary);
        padding: 2rem;
        border-radius: var(--radius-lg);
        border: 1px solid var(--border);
        transition: var(--transition);
    }
    
    .feature-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 24px var(--shadow-lg);
    }
    
    .feature-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
    }
    
    .feature-card h3 {
        font-size: 1.5rem;
        margin-bottom: 0.75rem;
    }
    
    .feature-card p {
        color: var(--text-secondary);
        line-height: 1.6;
    }
    
    .team-section {
        padding: 4rem 0;
    }
    
    .section-subtitle {
        text-align: center;
        color: var(--text-secondary);
        font-size: 1.125rem;
        margin-bottom: 3rem;
    }
    
    .team-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 2rem;
    }
    
    .team-member {
        background: var(--bg-primary);
        padding: 2rem;
        border-radius: var(--radius-lg);
        text-align: center;
        border: 1px solid var(--border);
        transition: var(--transition);
    }
    
    .team-member:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 24px var(--shadow-lg);
    }
    
    .member-avatar {
        width: 100px;
        height: 100px;
        border-radius: 50%;
        background: linear-gradient(135deg, var(--primary), var(--secondary));
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 3rem;
        margin: 0 auto 1.5rem;
    }
    
    .team-member h3 {
        font-size: 1.5rem;
        margin-bottom: 0.5rem;
    }
    
    .member-role {
        color: var(--primary);
        font-weight: 600;
        margin-bottom: 1rem;
    }
    
    .member-bio {
        color: var(--text-secondary);
        font-size: 0.875rem;
        line-height: 1.6;
    }
    
    .cta-section {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 5rem 0;
        color: white;
    }
    
    .cta-content {
        text-align: center;
        max-width: 600px;
        margin: 0 auto;
    }
    
    .cta-content h2 {
        font-size: 3rem;
        margin-bottom: 1rem;
    }
    
    .cta-content p {
        font-size: 1.25rem;
        margin-bottom: 2rem;
        opacity: 0.9;
    }
    
    .cta-buttons {
        display: flex;
        gap: 1rem;
        justify-content: center;
        flex-wrap: wrap;
    }
    
    @media (max-width: 768px) {
        .about-hero h1 {
            font-size: 2rem;
        }
        
        .about-content {
            grid-template-columns: 1fr;
            gap: 2rem;
        }
        
        .features-grid,
        .team-grid {
            grid-template-columns: 1fr;
        }
        
        .cta-content h2 {
            font-size: 2rem;
        }
    }
`;
document.head.appendChild(style);

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadTheme();
    updateAuthUI();
});
