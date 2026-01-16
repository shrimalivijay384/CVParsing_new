// Upload functionality
const uploadBox = document.getElementById('uploadBox');
const fileInput = document.getElementById('fileInput');
const uploadStatus = document.getElementById('uploadStatus');

// Handle click to upload
uploadBox.addEventListener('click', () => {
    fileInput.click();
});

// Handle file selection
fileInput.addEventListener('change', (e) => {
    handleFileUpload(e.target.files[0]);
});

// Handle drag and drop
uploadBox.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadBox.classList.add('dragover');
});

uploadBox.addEventListener('dragleave', () => {
    uploadBox.classList.remove('dragover');
});

uploadBox.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadBox.classList.remove('dragover');
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileUpload(files[0]);
    }
});

// Upload file function
async function handleFileUpload(file) {
    if (!file) return;

    // Validate file
    const allowedTypes = ['application/pdf', 'text/plain', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
    if (!allowedTypes.includes(file.type)) {
        showAlert('Invalid file type. Please upload PDF, TXT, or DOCX files.', 'error');
        return;
    }

    // Show upload status
    uploadBox.style.display = 'none';
    uploadStatus.style.display = 'flex';

    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            showAlert(`File "${file.name}" uploaded successfully!`, 'success');
            fileInput.value = '';
            uploadBox.style.display = 'block';
            uploadStatus.style.display = 'none';
            
            // Refresh CV list and statistics
            setTimeout(() => {
                location.reload();
            }, 1000);
        } else {
            showAlert(data.error || 'Upload failed', 'error');
            uploadBox.style.display = 'block';
            uploadStatus.style.display = 'none';
        }
    } catch (error) {
        console.error('Upload error:', error);
        showAlert('Upload failed. Please try again.', 'error');
        uploadBox.style.display = 'block';
        uploadStatus.style.display = 'none';
    }
}

// Parse CV function
async function parseCV(cvId) {
    if (!confirm('Start parsing this CV?')) return;

    const row = document.querySelector(`tr[data-cv-id="${cvId}"]`);
    const parseBtn = row.querySelector('.btn-parse');
    
    // Disable button and show loading
    parseBtn.disabled = true;
    const originalHTML = parseBtn.innerHTML;
    parseBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Parsing...';

    try {
        const response = await fetch(`/parse/${cvId}`, {
            method: 'POST'
        });

        const data = await response.json();

        if (response.ok) {
            showAlert('CV parsed successfully!', 'success');
            
            // Update statistics
            updateStatistics();
            
            // Refresh CV list
            setTimeout(() => {
                location.reload();
            }, 1000);
        } else {
            showAlert(data.error || 'Parsing failed', 'error');
            parseBtn.disabled = false;
            parseBtn.innerHTML = originalHTML;
        }
    } catch (error) {
        console.error('Parse error:', error);
        showAlert('Parsing failed. Please check your API key.', 'error');
        parseBtn.disabled = false;
        parseBtn.innerHTML = originalHTML;
    }
}

// View CV details
async function viewCV(cvId) {
    try {
        const response = await fetch(`/cv/${cvId}`);
        const cv = await response.json();

        if (response.ok) {
            displayCVModal(cv);
        } else {
            showAlert('Failed to load CV details', 'error');
        }
    } catch (error) {
        console.error('View error:', error);
        showAlert('Failed to load CV details', 'error');
    }
}

// Display CV details in modal
function displayCVModal(cv) {
    const modal = document.getElementById('cvModal');
    const modalBody = document.getElementById('modalBody');
    
    if (!cv.parsed_data) {
        modalBody.innerHTML = '<p>No parsed data available</p>';
        modal.style.display = 'block';
        return;
    }

    const data = cv.parsed_data;
    let html = `
        <h2>${data.personal_info.full_name || 'Unknown'}</h2>
        <div class="mt-20">
    `;

    // Personal Info
    if (data.personal_info) {
        html += `
            <div class="info-section">
                <h3><i class="fas fa-user"></i> Personal Information</h3>
                <div class="info-grid">
                    ${data.personal_info.email ? `<div class="info-item"><label>Email</label><p>${data.personal_info.email}</p></div>` : ''}
                    ${data.personal_info.phone ? `<div class="info-item"><label>Phone</label><p>${data.personal_info.phone}</p></div>` : ''}
                    ${data.personal_info.location ? `<div class="info-item"><label>Location</label><p>${data.personal_info.location}</p></div>` : ''}
                    ${data.personal_info.linkedin ? `<div class="info-item"><label>LinkedIn</label><p><a href="${data.personal_info.linkedin}" target="_blank">${data.personal_info.linkedin}</a></p></div>` : ''}
                    ${data.personal_info.github ? `<div class="info-item"><label>GitHub</label><p><a href="${data.personal_info.github}" target="_blank">${data.personal_info.github}</a></p></div>` : ''}
                </div>
            </div>
        `;
    }

    // Professional Summary
    if (data.professional_summary && (data.professional_summary.headline || data.professional_summary.summary)) {
        html += `
            <div class="info-section">
                <h3><i class="fas fa-briefcase"></i> Professional Summary</h3>
                ${data.professional_summary.headline ? `<p><strong>Headline:</strong> ${data.professional_summary.headline}</p>` : ''}
                ${data.professional_summary.summary ? `<p>${data.professional_summary.summary}</p>` : ''}
            </div>
        `;
    }

    // Education
    if (data.education && data.education.length > 0) {
        html += '<div class="info-section"><h3><i class="fas fa-graduation-cap"></i> Education</h3>';
        data.education.forEach(edu => {
            html += `
                <div class="array-item">
                    <h4>${edu.degree} in ${edu.field_of_study}</h4>
                    <div class="item-detail"><strong>Institution:</strong> ${edu.institution}</div>
                    ${edu.start_date ? `<div class="item-detail"><strong>Start Date:</strong> ${edu.start_date}</div>` : ''}
                    ${edu.end_date ? `<div class="item-detail"><strong>End Date:</strong> ${edu.end_date}</div>` : ''}
                    ${edu.gpa ? `<div class="item-detail"><strong>GPA:</strong> ${edu.gpa}</div>` : ''}
                    ${edu.description ? `<div class="item-detail"><strong>Description:</strong> ${edu.description}</div>` : ''}
                </div>
            `;
        });
        html += '</div>';
    }

    // Work Experience
    if (data.work_experience && data.work_experience.length > 0) {
        html += '<div class="info-section"><h3><i class="fas fa-suitcase"></i> Work Experience</h3>';
        data.work_experience.forEach(job => {
            html += `
                <div class="array-item">
                    <h4>${job.job_title} at ${job.company}</h4>
                    <div class="item-detail"><strong>Employment Type:</strong> ${job.employment_type || 'N/A'}</div>
                    ${job.location ? `<div class="item-detail"><strong>Location:</strong> ${job.location}</div>` : ''}
                    ${job.start_date ? `<div class="item-detail"><strong>Start Date:</strong> ${job.start_date}</div>` : ''}
                    ${job.end_date ? `<div class="item-detail"><strong>End Date:</strong> ${job.end_date}</div>` : ''}
                    ${job.is_current ? `<div class="item-detail"><strong>Currently Working:</strong> ${job.is_current ? 'Yes' : 'No'}</div>` : ''}
                    ${job.description ? `<div class="item-detail"><strong>Description:</strong> ${job.description}</div>` : ''}
                    ${job.key_achievements && job.key_achievements.length > 0 ? `
                        <div class="item-detail">
                            <strong>Key Achievements:</strong>
                            <ul style="margin-left: 20px; margin-top: 5px;">
                                ${job.key_achievements.map(achievement => `<li>${achievement}</li>`).join('')}
                            </ul>
                        </div>
                    ` : ''}
                </div>
            `;
        });
        html += '</div>';
    }

    // Skills
    if (data.skills && data.skills.length > 0) {
        html += '<div class="info-section"><h3><i class="fas fa-star"></i> Skills</h3>';
        html += '<div class="info-grid">';
        data.skills.forEach(skill => {
            html += `
                <div class="info-item">
                    <label>${skill.skill_name}</label>
                    <p>
                        Proficiency: ${skill.proficiency_level || 'N/A'}
                        ${skill.years_of_experience ? ` • ${skill.years_of_experience} years` : ''}
                    </p>
                </div>
            `;
        });
        html += '</div></div>';
    }

    // Certifications
    if (data.certifications && data.certifications.length > 0) {
        html += '<div class="info-section"><h3><i class="fas fa-certificate"></i> Certifications</h3>';
        data.certifications.forEach(cert => {
            html += `
                <div class="array-item">
                    <h4>${cert.certification_name}</h4>
                    <div class="item-detail"><strong>Organization:</strong> ${cert.issuing_organization}</div>
                    ${cert.issue_date ? `<div class="item-detail"><strong>Issue Date:</strong> ${cert.issue_date}</div>` : ''}
                    ${cert.expiration_date ? `<div class="item-detail"><strong>Expiration Date:</strong> ${cert.expiration_date}</div>` : ''}
                    ${cert.credential_id ? `<div class="item-detail"><strong>Credential ID:</strong> ${cert.credential_id}</div>` : ''}
                </div>
            `;
        });
        html += '</div>';
    }

    // Projects
    if (data.projects && data.projects.length > 0) {
        html += '<div class="info-section"><h3><i class="fas fa-code"></i> Projects</h3>';
        data.projects.forEach(project => {
            html += `
                <div class="array-item">
                    <h4>${project.project_name}</h4>
                    ${project.description ? `<div class="item-detail"><strong>Description:</strong> ${project.description}</div>` : ''}
                    ${project.technologies && project.technologies.length > 0 ? `
                        <div class="item-detail">
                            <strong>Technologies:</strong> ${project.technologies.join(', ')}
                        </div>
                    ` : ''}
                    ${project.link ? `<div class="item-detail"><strong>Link:</strong> <a href="${project.link}" target="_blank">${project.link}</a></div>` : ''}
                    ${project.start_date ? `<div class="item-detail"><strong>Start Date:</strong> ${project.start_date}</div>` : ''}
                    ${project.end_date ? `<div class="item-detail"><strong>End Date:</strong> ${project.end_date}</div>` : ''}
                </div>
            `;
        });
        html += '</div>';
    }

    // Languages
    if (data.languages && data.languages.length > 0) {
        html += '<div class="info-section"><h3><i class="fas fa-globe"></i> Languages</h3>';
        html += '<div class="info-grid">';
        data.languages.forEach(lang => {
            html += `
                <div class="info-item">
                    <label>${lang.language}</label>
                    <p>Proficiency: ${lang.proficiency}</p>
                </div>
            `;
        });
        html += '</div></div>';
    }

    // Raw JSON
    html += `
        <div class="info-section">
            <h3><i class="fas fa-code"></i> Raw JSON Data</h3>
            <div class="json-display">
                <pre>${JSON.stringify(data, null, 2)}</pre>
            </div>
        </div>
        </div>
    `;

    modalBody.innerHTML = html;
    document.getElementById('cvModal').style.display = 'block';
}

// Close modal
function closeCVModal() {
    document.getElementById('cvModal').style.display = 'none';
}

// Delete CV
async function deleteCV(cvId) {
    if (!confirm('Are you sure you want to delete this CV? This action cannot be undone.')) return;

    try {
        const response = await fetch(`/delete/${cvId}`, {
            method: 'DELETE'
        });

        const data = await response.json();

        if (response.ok) {
            showAlert('CV deleted successfully!', 'success');
            setTimeout(() => {
                location.reload();
            }, 1000);
        } else {
            showAlert(data.error || 'Delete failed', 'error');
        }
    } catch (error) {
        console.error('Delete error:', error);
        showAlert('Delete failed. Please try again.', 'error');
    }
}

// Search function
document.getElementById('searchBtn').addEventListener('click', async () => {
    const query = document.getElementById('searchInput').value.trim();
    const field = document.getElementById('searchField').value;

    if (!query) {
        showAlert('Please enter a search query', 'error');
        return;
    }

    try {
        const url = `/search?q=${encodeURIComponent(query)}${field ? `&field=${field}` : ''}`;
        const response = await fetch(url);
        const data = await response.json();

        if (response.ok) {
            displaySearchResults(data.results);
            showAlert(`Found ${data.count} result(s)`, 'success');
        } else {
            showAlert(data.error || 'Search failed', 'error');
        }
    } catch (error) {
        console.error('Search error:', error);
        showAlert('Search failed. Please try again.', 'error');
    }
});

// Display search results
function displaySearchResults(results) {
    const cvsList = document.getElementById('cvsList');
    
    if (results.length === 0) {
        cvsList.innerHTML = '<tr><td colspan="5" class="text-center">No results found</td></tr>';
        return;
    }

    cvsList.innerHTML = results.map(cv => `
        <tr class="cv-row" data-cv-id="${cv['id']}">
            <td><i class="fas fa-file"></i> ${cv['filename']}</td>
            <td>${cv['uploaded_at']}</td>
            <td>
                <span class="badge badge-${cv['status']}">${cv['status']}</span>
            </td>
            <td>${cv['parsed_at'] || '-'}</td>
            <td class="actions">
                ${cv['status'] === 'pending' ? `
                    <button class="btn btn-sm btn-parse" onclick="parseCV(${cv['id']})">
                        <i class="fas fa-magic"></i> Parse
                    </button>
                ` : cv['status'] === 'parsed' ? `
                    <button class="btn btn-sm btn-view" onclick="viewCV(${cv['id']})">
                        <i class="fas fa-eye"></i> View
                    </button>
                ` : ''}
                <button class="btn btn-sm btn-delete" onclick="deleteCV(${cv['id']})">
                    <i class="fas fa-trash"></i> Delete
                </button>
            </td>
        </tr>
    `).join('');
}

// Update statistics
async function updateStatistics() {
    try {
        const response = await fetch('/stats');
        const stats = await response.json();

        if (response.ok) {
            document.getElementById('stat-total').textContent = stats.total_cvs;
            document.getElementById('stat-parsed').textContent = stats.parsed_cvs;
            document.getElementById('stat-pending').textContent = stats.pending_cvs;
            document.getElementById('stat-failed').textContent = stats.failed_cvs;
        }
    } catch (error) {
        console.error('Stats error:', error);
    }
}

// Show alert message
function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        <span>${message}</span>
    `;

    const container = document.querySelector('.container');
    container.insertBefore(alertDiv, container.firstChild);

    // Remove alert after 5 seconds
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

// Close modal when clicking outside
window.addEventListener('click', (event) => {
    const modal = document.getElementById('cvModal');
    if (event.target === modal) {
        modal.style.display = 'none';
    }
});

// Refresh statistics on page load
document.addEventListener('DOMContentLoaded', () => {
    updateStatistics();
    // Auto-refresh statistics every 10 seconds
    setInterval(updateStatistics, 10000);
});
