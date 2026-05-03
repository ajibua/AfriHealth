// Blood Pressure Checker
function checkBloodPressure() {
    const systolic = parseInt(document.getElementById('systolic').value);
    const diastolic = parseInt(document.getElementById('diastolic').value);
    const resultDiv = document.getElementById('bp-result');
    
    if (!systolic || !diastolic) {
        resultDiv.className = 'result-box result-warning show';
        resultDiv.innerHTML = '<strong>Please enter both values</strong>';
        return;
    }
    
    let category, advice, className;
    
    if (systolic < 90 || diastolic < 60) {
        category = 'Low Blood Pressure (Hypotension)';
        advice = 'Your blood pressure is lower than normal. Consider consulting a doctor if you experience dizziness, fainting, or fatigue.';
        className = 'result-warning';
    } else if (systolic < 120 && diastolic < 80) {
        category = 'Normal Blood Pressure';
        advice = 'Excellent! Your blood pressure is in the healthy range. Maintain a healthy lifestyle to keep it this way.';
        className = 'result-normal';
    } else if (systolic < 130 && diastolic < 80) {
        category = 'Elevated Blood Pressure';
        advice = 'Your blood pressure is slightly elevated. Focus on lifestyle changes like diet and exercise to prevent hypertension.';
        className = 'result-warning';
    } else if (systolic < 140 || diastolic < 90) {
        category = 'Stage 1 Hypertension';
        advice = 'You have high blood pressure. Consult your doctor about lifestyle changes and possible medication.';
        className = 'result-danger';
    } else if (systolic < 180 && diastolic < 120) {
        category = 'Stage 2 Hypertension';
        advice = 'Your blood pressure is significantly high. Please consult a doctor soon for proper treatment.';
        className = 'result-danger';
    } else {
        category = 'Hypertensive Crisis';
        advice = 'URGENT: Your blood pressure is dangerously high. Seek immediate medical attention!';
        className = 'result-danger';
    }
    
    resultDiv.className = `result-box ${className} show`;
    resultDiv.innerHTML = `
        <strong>${category}</strong>
        <p style="margin-top: 0.5rem;">${systolic}/${diastolic} mmHg</p>
        <p class="info-text">${advice}</p>
    `;
}

// Heart Rate Monitor
function checkHeartRate() {
    const heartRate = parseInt(document.getElementById('heartRate').value);
    const age = parseInt(document.getElementById('age').value);
    const activity = document.getElementById('activity').value;
    const resultDiv = document.getElementById('hr-result');
    
    if (!heartRate || !age) {
        resultDiv.className = 'result-box result-warning show';
        resultDiv.innerHTML = '<strong>Please enter heart rate and age</strong>';
        return;
    }
    
    // Calculate max heart rate and zones
    const maxHR = 220 - age;
    const restingNormalMin = 60;
    const restingNormalMax = 100;
    
    let status, advice, className;
    
    if (activity === 'resting') {
        if (heartRate < 40) {
            status = 'Very Low (Bradycardia)';
            advice = 'Your resting heart rate is very low. If you\'re not an athlete, consult a doctor.';
            className = 'result-warning';
        } else if (heartRate < restingNormalMin) {
            status = 'Low (Athletic Range)';
            advice = 'Your resting heart rate is low, which is common in athletes and indicates good cardiovascular fitness.';
            className = 'result-normal';
        } else if (heartRate <= restingNormalMax) {
            status = 'Normal Resting Heart Rate';
            advice = 'Your resting heart rate is in the healthy range. Keep up the good work!';
            className = 'result-normal';
        } else if (heartRate <= 120) {
            status = 'Elevated';
            advice = 'Your resting heart rate is higher than normal. Consider stress management, exercise, and consult a doctor if persistent.';
            className = 'result-warning';
        } else {
            status = 'Very High (Tachycardia)';
            advice = 'Your resting heart rate is very high. Please consult a doctor soon.';
            className = 'result-danger';
        }
    } else {
        const percentMax = (heartRate / maxHR) * 100;
        
        if (percentMax < 50) {
            status = 'Very Light Intensity';
            advice = 'Your heart rate is in the warm-up zone. Good for recovery and cool-down.';
            className = 'result-info';
        } else if (percentMax < 60) {
            status = 'Light Intensity (Fat Burn Zone)';
            advice = 'You\'re in the fat-burning zone. Good for weight loss and endurance building.';
            className = 'result-normal';
        } else if (percentMax < 70) {
            status = 'Moderate Intensity (Aerobic Zone)';
            advice = 'You\'re in the aerobic zone. Excellent for cardiovascular fitness!';
            className = 'result-normal';
        } else if (percentMax < 85) {
            status = 'Hard Intensity (Anaerobic Zone)';
            advice = 'You\'re working hard! This improves performance and speed.';
            className = 'result-warning';
        } else if (percentMax < 100) {
            status = 'Maximum Effort';
            advice = 'You\'re at maximum effort. Only sustainable for short bursts.';
            className = 'result-danger';
        } else {
            status = 'Above Maximum';
            advice = 'Your heart rate exceeds your calculated maximum. Slow down and monitor closely.';
            className = 'result-danger';
        }
    }
    
    resultDiv.className = `result-box ${className} show`;
    resultDiv.innerHTML = `
        <strong>${status}</strong>
        <p style="margin-top: 0.5rem;">${heartRate} BPM (Max HR: ${maxHR} BPM)</p>
        <p class="info-text">${advice}</p>
    `;
}

// Blood Group Determination
function determineBloodGroup() {
    const parent1 = document.getElementById('parent1Blood').value;
    const parent2 = document.getElementById('parent2Blood').value;
    const resultDiv = document.getElementById('blood-result');
    
    if (!parent1 || !parent2) {
        resultDiv.className = 'result-box result-warning show';
        resultDiv.innerHTML = '<strong>Please select both parent blood groups</strong>';
        return;
    }
    
    const possibleGroups = calculatePossibleBloodGroups(parent1, parent2);
    
    resultDiv.className = 'result-box result-info show';
    resultDiv.innerHTML = `
        <strong>Possible Blood Groups for Child</strong>
        <p style="margin-top: 0.5rem;">Parent 1: ${parent1} | Parent 2: ${parent2}</p>
        <p style="margin-top: 1rem; font-size: 1.1rem; font-weight: 600;">${possibleGroups.join(', ')}</p>
        <p class="info-text" style="margin-top: 1rem;">
            <strong>Note:</strong> This is a simplified calculation based on ABO blood groups only. 
            Rh factor (+ or -) and other factors can affect the actual blood group. 
            A blood test is required for accurate determination.
        </p>
    `;
}

function calculatePossibleBloodGroups(parent1, parent2) {
    const combinations = {
        'A-A': ['A', 'O'],
        'A-B': ['A', 'B', 'AB', 'O'],
        'A-AB': ['A', 'B', 'AB'],
        'A-O': ['A', 'O'],
        'B-B': ['B', 'O'],
        'B-AB': ['A', 'B', 'AB'],
        'B-O': ['B', 'O'],
        'AB-AB': ['A', 'B', 'AB'],
        'AB-O': ['A', 'B'],
        'O-O': ['O']
    };
    
    const key1 = `${parent1}-${parent2}`;
    const key2 = `${parent2}-${parent1}`;
    
    return combinations[key1] || combinations[key2] || ['Unknown'];
}

// Genotype Compatibility Checker
function checkGenotypeCompatibility() {
    const genotype1 = document.getElementById('genotype1').value;
    const genotype2 = document.getElementById('genotype2').value;
    const resultDiv = document.getElementById('genotype-result');
    
    if (!genotype1 || !genotype2) {
        resultDiv.className = 'result-box result-warning show';
        resultDiv.innerHTML = '<strong>Please select both genotypes</strong>';
        return;
    }
    
    const compatibility = assessGenotypeCompatibility(genotype1, genotype2);
    
    resultDiv.className = `result-box ${compatibility.className} show`;
    resultDiv.innerHTML = `
        <strong>${compatibility.status}</strong>
        <p style="margin-top: 0.5rem;">${genotype1} + ${genotype2}</p>
        <p style="margin-top: 1rem;"><strong>Possible Child Genotypes:</strong></p>
        <p style="font-weight: 600;">${compatibility.offspring.join(', ')}</p>
        <p class="info-text" style="margin-top: 1rem;">${compatibility.advice}</p>
        ${compatibility.risk ? `<p style="margin-top: 0.5rem; color: #c53030; font-weight: 600;">WARNING: ${compatibility.risk}</p>` : ''}
    `;
}

function assessGenotypeCompatibility(g1, g2) {
    const riskCombinations = {
        'AS-AS': {
            status: 'Moderate Risk',
            offspring: ['AA (25%)', 'AS (50%)', 'SS (25%)'],
            advice: 'There is a 25% chance of having a child with sickle cell disease (SS). Genetic counseling is recommended.',
            risk: 'Risk of SS: 25%',
            className: 'result-warning'
        },
        'AS-SS': {
            status: 'High Risk',
            offspring: ['AS (50%)', 'SS (50%)'],
            advice: 'There is a 50% chance of having a child with sickle cell disease. This combination is not recommended.',
            risk: 'Risk of SS: 50%',
            className: 'result-danger'
        },
        'SS-SS': {
            status: 'Very High Risk',
            offspring: ['SS (100%)'],
            advice: 'All children will have sickle cell disease. This combination is strongly discouraged.',
            risk: 'Risk of SS: 100%',
            className: 'result-danger'
        },
        'AS-AC': {
            status: 'Moderate Risk',
            offspring: ['AA (25%)', 'AS (25%)', 'AC (25%)', 'SC (25%)'],
            advice: 'There is a 25% chance of SC disease. Genetic counseling recommended.',
            risk: 'Risk of SC: 25%',
            className: 'result-warning'
        },
        'AS-SC': {
            status: 'High Risk',
            offspring: ['AS (25%)', 'AC (25%)', 'SS (25%)', 'SC (25%)'],
            advice: 'Multiple risk factors present. Genetic counseling strongly recommended.',
            risk: 'Risk of SS or SC: 50%',
            className: 'result-danger'
        },
        'AA-AA': {
            status: 'Compatible - No Risk',
            offspring: ['AA (100%)'],
            advice: 'Excellent! All children will have normal hemoglobin (AA). No risk of sickle cell disease.',
            risk: null,
            className: 'result-normal'
        },
        'AA-AS': {
            status: 'Compatible - Low Risk',
            offspring: ['AA (50%)', 'AS (50%)'],
            advice: 'Good compatibility. Children will either be AA or AS (carrier). No risk of sickle cell disease.',
            risk: null,
            className: 'result-normal'
        },
        'AA-SS': {
            status: 'Compatible - Carrier Risk',
            offspring: ['AS (100%)'],
            advice: 'All children will be carriers (AS) but will not have sickle cell disease.',
            risk: null,
            className: 'result-info'
        },
        'AA-AC': {
            status: 'Compatible - Low Risk',
            offspring: ['AA (50%)', 'AC (50%)'],
            advice: 'Good compatibility. Children will either be AA or AC (carrier). No risk of serious disease.',
            risk: null,
            className: 'result-normal'
        },
        'AA-SC': {
            status: 'Compatible - Carrier Risk',
            offspring: ['AS (50%)', 'AC (50%)'],
            advice: 'Children will be carriers but will not have sickle cell disease.',
            risk: null,
            className: 'result-info'
        }
    };
    
    const key1 = `${g1}-${g2}`;
    const key2 = `${g2}-${g1}`;
    
    return riskCombinations[key1] || riskCombinations[key2] || {
        status: 'Unknown Combination',
        offspring: ['Consult a genetic counselor'],
        advice: 'Please consult a genetic counselor for accurate assessment.',
        risk: null,
        className: 'result-info'
    };
}

// Made with Bob
