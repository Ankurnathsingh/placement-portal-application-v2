<template>
    <div>
        <h3>Student Profile</h3>

        <div class="card shadow" style="max-width: 600px;">
            <div class="card-header bg-primary text-white">
                <h5 class="mb-0">{{ student.full_name }}</h5>
            </div>

            <div class="card-body">
                <p><strong>ID:</strong> {{ student.id }}</p>
                <p><strong>Roll No:</strong> {{ student.roll_no }}</p>
                <p><strong>Department:</strong> {{ student.department }}</p>
                <p><strong>CGPA:</strong> {{ student.cgpa }}</p>
                <p><strong>Email:</strong> {{ student.email }}</p>

                <p>
                    <strong>Resume:</strong>
                    <a :href="resumeUrl" target="_blank" class="btn btn-sm btn-outline-primary ms-2">View Resume</a>
                </p>

                <p>
                    <strong>Blacklisted:</strong>
                    <span v-if="student.is_blacklisted" class="badge bg-danger ms-2">Yes</span>
                    <span v-else class="badge bg-success ms-2">No</span>
                </p>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRoute } from "vue-router";
import { getApplicantStudent } from "../../services/company";
import { API_BASE_URL } from "../../services/api";

const route = useRoute();
const student = ref({});

const resumeUrl = computed(() => {
    if (!student.value.resume_url) {
        return "#";
    }

    return `${API_BASE_URL}${student.value.resume_url}`;
});

const loadStudent = async () => {
    try {
        const response = await getApplicantStudent(route.params.id);
        student.value = response.data.student;
    }
    catch (error) {
        console.log(error);
    }
};

onMounted(loadStudent);
</script>