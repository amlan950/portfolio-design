// Portfolio Admin Panel JavaScript
class PortfolioAdmin {
    constructor() {
        this.projects = [
            {
                id: 1,
                title: "AI-Powered Medical Diagnostics Platform",
                description: "A comprehensive machine learning system for analyzing medical imaging data and providing diagnostic insights to healthcare professionals.",
                category: "Healthcare",
                privacy_level: "nda_required",
                github_url: "https://github.com/username/med-diagnostics",
                live_url: "https://medtech-demo.com",
                technologies: ["Python", "TensorFlow", "FastAPI", "React", "PostgreSQL"],
                created_date: "2024-03-15",
                status: "published",
                featured: true
            },
            {
                id: 2,
                title: "Precision Agriculture IoT System",
                description: "IoT-based monitoring system for crop health, soil conditions, and automated irrigation management using computer vision and sensor networks.",
                category: "Agriculture", 
                privacy_level: "public",
                github_url: "https://github.com/username/agri-iot",
                live_url: "https://croptech.demo.com",
                technologies: ["Python", "OpenCV", "Arduino", "LoRaWAN", "MongoDB"],
                created_date: "2024-02-20",
                status: "published",
                featured: true
            },
            {
                id: 3,
                title: "Surgical Navigation AR System",
                description: "Augmented reality application for surgical navigation, providing real-time overlay of patient data and surgical guidance.",
                category: "Surgery",
                privacy_level: "nda_required", 
                github_url: "",
                live_url: "",
                technologies: ["Unity", "ARCore", "C#", "Medical Imaging"],
                created_date: "2024-01-10",
                status: "draft",
                featured: false
            },
            {
                id: 4,
                title: "Industrial Metrology Calibration Tool",
                description: "High-precision measurement and calibration software for industrial equipment with automated reporting and compliance tracking.",
                category: "Metrology",
                privacy_level: "public",
                github_url: "https://github.com/username/metrology-cal",
                live_url: "https://precision-tools.demo.com", 
                technologies: ["C++", "Qt", "SQLite", "Statistical Analysis"],
                created_date: "2023-12-05",
                status: "published",
                featured: false
            },
            {
                id: 5,
                title: "VR Training Simulator for Manufacturing",
                description: "Immersive virtual reality training platform for complex manufacturing processes with haptic feedback and performance analytics.",
                category: "AR/VR",
                privacy_level: "public",
                github_url: "https://github.com/username/vr-training",
                live_url: "https://vr-manufacturing.demo.com",
                technologies: ["Unity", "VR SDK", "C#", "3D Modeling", "Analytics"],
                created_date: "2023-11-18",
                status: "published", 
                featured: true
            }
        ];

        this.currentEditingProject = null;
        this.uploadedFiles = [];
        this.isAuthenticated = false;
        
        this.initializeApp();
    }

    initializeApp() {
        this.bindEvents();
        this.initializeTheme();
        this.updateDashboardStats();
        this.renderProjectsTable();
    }

    bindEvents() {
        // Login form
        document.getElementById('loginForm').addEventListener('submit', (e) => this.handleLogin(e));
        
        // Logout
        document.getElementById('logoutBtn').addEventListener('click', () => this.handleLogout());
        
        // Theme toggles
        document.getElementById('themeToggle').addEventListener('click', () => this.toggleTheme());
        document.getElementById('themeToggleLogin').addEventListener('click', () => this.toggleTheme());
        
        // Navigation
        document.querySelectorAll('.nav-item').forEach(item => {
            item.addEventListener('click', (e) => this.handleNavigation(e));
        });
        
        // Project management
        document.getElementById('addProjectBtn').addEventListener('click', () => this.openProjectModal());
        document.getElementById('projectForm').addEventListener('submit', (e) => this.handleProjectSubmit(e));
        
        // Modal controls
        document.getElementById('closeModal').addEventListener('click', () => this.closeModal('projectModal'));
        document.getElementById('cancelBtn').addEventListener('click', () => this.closeModal('projectModal'));
        document.getElementById('closeDeleteModal').addEventListener('click', () => this.closeModal('deleteModal'));
        document.getElementById('cancelDeleteBtn').addEventListener('click', () => this.closeModal('deleteModal'));
        document.getElementById('confirmDeleteBtn').addEventListener('click', () => this.confirmDelete());
        
        // Search and filters
        document.getElementById('searchInput').addEventListener('input', (e) => this.handleSearch(e));
        document.getElementById('categoryFilter').addEventListener('change', () => this.applyFilters());
        document.getElementById('statusFilter').addEventListener('change', () => this.applyFilters());
        document.getElementById('privacyFilter').addEventListener('change', () => this.applyFilters());
        
        // Media upload
        this.setupMediaUpload();
        
        // Close modals on outside click
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('modal')) {
                this.closeModal(e.target.id);
            }
        });
    }

    initializeTheme() {
        const savedTheme = localStorage.getItem('theme') || 'light';
        document.body.setAttribute('data-theme', savedTheme);
        this.updateThemeIcon();
    }

    toggleTheme() {
        const currentTheme = document.body.getAttribute('data-theme');
        const newTheme = currentTheme === 'light' ? 'dark' : 'light';
        document.body.setAttribute('data-theme', newTheme);
        localStorage.setItem('theme', newTheme);
        this.updateThemeIcon();
    }

    updateThemeIcon() {
        const icons = document.querySelectorAll('.theme-icon');
        const currentTheme = document.body.getAttribute('data-theme');
        icons.forEach(icon => {
            icon.textContent = currentTheme === 'light' ? '🌙' : '☀️';
        });
    }

    handleLogin(e) {
        e.preventDefault();
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        
        // Simple authentication (in real app, this would be server-side)
        if (username === 'admin' && password === 'password') {
            this.isAuthenticated = true;
            document.getElementById('loginScreen').classList.add('hidden');
            document.getElementById('mainApp').classList.remove('hidden');
            this.showNotification('Login successful!', 'success');
        } else {
            this.showNotification('Invalid credentials. Use admin/password', 'error');
        }
    }

    handleLogout() {
        this.isAuthenticated = false;
        document.getElementById('loginScreen').classList.remove('hidden');
        document.getElementById('mainApp').classList.add('hidden');
        this.showNotification('Logged out successfully', 'info');
    }

    handleNavigation(e) {
        e.preventDefault();
        const targetSection = e.currentTarget.getAttribute('data-section');
        
        // Update nav items
        document.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
        e.currentTarget.classList.add('active');
        
        // Update content sections
        document.querySelectorAll('.content-section').forEach(section => section.classList.remove('active'));
        document.getElementById(`${targetSection}Section`).classList.add('active');
    }

    updateDashboardStats() {
        const totalProjects = this.projects.length;
        const publishedProjects = this.projects.filter(p => p.status === 'published').length;
        const ndaProjects = this.projects.filter(p => p.privacy_level === 'nda_required').length;
        const featuredProjects = this.projects.filter(p => p.featured).length;
        
        document.getElementById('totalProjects').textContent = totalProjects;
        document.getElementById('publishedProjects').textContent = publishedProjects;
        document.getElementById('ndaProjects').textContent = ndaProjects;
        document.getElementById('featuredProjects').textContent = featuredProjects;
    }

    renderProjectsTable(filteredProjects = null) {
        const projects = filteredProjects || this.projects;
        const tbody = document.getElementById('projectsTableBody');
        
        tbody.innerHTML = projects.map(project => `
            <tr data-project-id="${project.id}">
                <td>
                    <strong>${project.title}</strong>
                    <br>
                    <small style="color: var(--color-text-secondary);">${project.description.substring(0, 80)}...</small>
                </td>
                <td>${project.category}</td>
                <td><span class="status-badge ${project.status}">${project.status}</span></td>
                <td><span class="privacy-badge ${project.privacy_level}">${project.privacy_level.replace('_', ' ')}</span></td>
                <td>${project.featured ? '⭐' : ''}</td>
                <td>
                    <div class="action-buttons">
                        <button class="btn-icon" onclick="portfolioAdmin.editProject(${project.id})" title="Edit">✏️</button>
                        <button class="btn-icon btn-danger" onclick="portfolioAdmin.deleteProject(${project.id})" title="Delete">🗑️</button>
                    </div>
                </td>
            </tr>
        `).join('');
    }

    openProjectModal(project = null) {
        this.currentEditingProject = project;
        const modal = document.getElementById('projectModal');
        const modalTitle = document.getElementById('modalTitle');
        const form = document.getElementById('projectForm');
        
        if (project) {
            modalTitle.textContent = 'Edit Project';
            this.populateProjectForm(project);
        } else {
            modalTitle.textContent = 'Add New Project';
            form.reset();
            this.clearMediaPreview();
        }
        
        modal.classList.remove('hidden');
    }

    populateProjectForm(project) {
        document.getElementById('projectTitle').value = project.title;
        document.getElementById('projectCategory').value = project.category;
        document.getElementById('projectDescription').value = project.description;
        document.getElementById('projectPrivacy').value = project.privacy_level;
        document.getElementById('projectStatus').value = project.status;
        document.getElementById('githubUrl').value = project.github_url || '';
        document.getElementById('liveUrl').value = project.live_url || '';
        document.getElementById('technologies').value = Array.isArray(project.technologies) ? project.technologies.join(', ') : project.technologies;
        document.getElementById('projectFeatured').checked = project.featured;
    }

    handleProjectSubmit(e) {
        e.preventDefault();
        const formData = new FormData(e.target);
        const projectData = {
            title: formData.get('title'),
            category: formData.get('category'),
            description: formData.get('description'),
            privacy_level: formData.get('privacy_level'),
            status: formData.get('status'),
            github_url: formData.get('github_url'),
            live_url: formData.get('live_url'),
            technologies: formData.get('technologies').split(',').map(t => t.trim()),
            featured: formData.get('featured') === 'on',
            created_date: new Date().toISOString().split('T')[0]
        };
        
        if (this.currentEditingProject) {
            // Update existing project
            const index = this.projects.findIndex(p => p.id === this.currentEditingProject.id);
            this.projects[index] = { ...this.currentEditingProject, ...projectData };
            this.showNotification('Project updated successfully!', 'success');
        } else {
            // Add new project
            const newId = Math.max(...this.projects.map(p => p.id)) + 1;
            this.projects.push({ id: newId, ...projectData });
            this.showNotification('Project created successfully!', 'success');
        }
        
        this.closeModal('projectModal');
        this.renderProjectsTable();
        this.updateDashboardStats();
    }

    editProject(id) {
        const project = this.projects.find(p => p.id === id);
        if (project) {
            this.openProjectModal(project);
        }
    }

    deleteProject(id) {
        this.projectToDelete = id;
        document.getElementById('deleteModal').classList.remove('hidden');
    }

    confirmDelete() {
        if (this.projectToDelete) {
            this.projects = this.projects.filter(p => p.id !== this.projectToDelete);
            this.renderProjectsTable();
            this.updateDashboardStats();
            this.showNotification('Project deleted successfully!', 'success');
            this.closeModal('deleteModal');
            this.projectToDelete = null;
        }
    }

    closeModal(modalId) {
        document.getElementById(modalId).classList.add('hidden');
        if (modalId === 'projectModal') {
            this.currentEditingProject = null;
            this.clearMediaPreview();
        }
    }

    handleSearch(e) {
        const searchTerm = e.target.value.toLowerCase();
        this.applyFilters(searchTerm);
    }

    applyFilters(searchTerm = '') {
        const categoryFilter = document.getElementById('categoryFilter').value;
        const statusFilter = document.getElementById('statusFilter').value;
        const privacyFilter = document.getElementById('privacyFilter').value;
        const currentSearchTerm = searchTerm || document.getElementById('searchInput').value.toLowerCase();
        
        let filteredProjects = this.projects.filter(project => {
            const matchesSearch = !currentSearchTerm || 
                project.title.toLowerCase().includes(currentSearchTerm) ||
                project.description.toLowerCase().includes(currentSearchTerm) ||
                project.category.toLowerCase().includes(currentSearchTerm);
            
            const matchesCategory = !categoryFilter || project.category === categoryFilter;
            const matchesStatus = !statusFilter || project.status === statusFilter;
            const matchesPrivacy = !privacyFilter || project.privacy_level === privacyFilter;
            
            return matchesSearch && matchesCategory && matchesStatus && matchesPrivacy;
        });
        
        this.renderProjectsTable(filteredProjects);
    }

    setupMediaUpload() {
        const uploadArea = document.getElementById('mediaUploadArea');
        const fileInput = document.getElementById('mediaUpload');
        
        uploadArea.addEventListener('click', () => fileInput.click());
        
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });
        
        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragover');
        });
        
        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            this.handleFileUpload(e.dataTransfer.files);
        });
        
        fileInput.addEventListener('change', (e) => {
            this.handleFileUpload(e.target.files);
        });
    }

    handleFileUpload(files) {
        const preview = document.getElementById('mediaPreview');
        
        Array.from(files).forEach(file => {
            if (file.type.startsWith('image/')) {
                const reader = new FileReader();
                reader.onload = (e) => {
                    const mediaItem = document.createElement('div');
                    mediaItem.className = 'media-item';
                    mediaItem.innerHTML = `
                        <img src="${e.target.result}" alt="${file.name}">
                        <button class="media-remove" onclick="this.parentElement.remove()">×</button>
                        <small>${file.name}</small>
                    `;
                    preview.appendChild(mediaItem);
                };
                reader.readAsDataURL(file);
            } else {
                // For non-image files, show a placeholder
                const mediaItem = document.createElement('div');
                mediaItem.className = 'media-item';
                mediaItem.innerHTML = `
                    <div style="padding: 20px; background: var(--color-bg-1); border-radius: var(--radius-sm);">
                        📄
                    </div>
                    <button class="media-remove" onclick="this.parentElement.remove()">×</button>
                    <small>${file.name}</small>
                `;
                preview.appendChild(mediaItem);
            }
            
            this.uploadedFiles.push(file);
        });
        
        this.showNotification(`${files.length} file(s) uploaded successfully!`, 'success');
    }

    clearMediaPreview() {
        document.getElementById('mediaPreview').innerHTML = '';
        this.uploadedFiles = [];
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 12px 20px;
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-base);
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            z-index: 10000;
            max-width: 300px;
            animation: slideIn 0.3s ease;
        `;
        
        // Add color based on type
        if (type === 'success') {
            notification.style.borderLeftColor = '#16a34a';
            notification.style.borderLeftWidth = '4px';
        } else if (type === 'error') {
            notification.style.borderLeftColor = '#dc2626';
            notification.style.borderLeftWidth = '4px';
        } else if (type === 'warning') {
            notification.style.borderLeftColor = '#d97706';
            notification.style.borderLeftWidth = '4px';
        } else {
            notification.style.borderLeftColor = 'var(--color-primary)';
            notification.style.borderLeftWidth = '4px';
        }
        
        notification.textContent = message;
        document.body.appendChild(notification);
        
        // Add slide in animation
        const style = document.createElement('style');
        style.textContent = `
            @keyframes slideIn {
                from { transform: translateX(100%); opacity: 0; }
                to { transform: translateX(0); opacity: 1; }
            }
        `;
        document.head.appendChild(style);
        
        // Remove after 3 seconds
        setTimeout(() => {
            notification.style.animation = 'slideIn 0.3s ease reverse';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }, 3000);
    }
}

// Initialize the application
const portfolioAdmin = new PortfolioAdmin();

// Make functions globally available for inline event handlers
window.portfolioAdmin = portfolioAdmin;