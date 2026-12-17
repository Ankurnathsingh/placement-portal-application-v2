<template>
    <div>
        <h3>Student Profile</h3>

        <div v-if="loading" class="text-center mt-5">
            <div class="spinner-border text-primary"></div>
        </div>

        <div v-else-if="student" class="card shadow" style="max-width: 600px;">
            <div class="card-header bg-primary text-white">
                <h5 class="mb-0">{{ student.full_name }}</h5>
            </div>

            <div class="card-body">
                <p>
                    <strong>ID:</strong>
                    {{ student.id }}
                </p>

                <p>
                    <strong>Roll No:</strong>
                    {{ student.roll_no }}
                </p>

                <p>
                    <strong>Department:</strong>
                    {{ student.department }}
                </p>

                <p>
                    <strong>CGPA:</strong>
                    {{ student.cgpa }}
                </p>

                <p>
                    <strong>Email:</strong>
                    {{ student.email }}
                </p>

                <p>
                    <strong>Education:</strong>
                    <span v-if="student.education">{{ student.education }}</span>
                    <span v-else class="text-muted">Not added</span>
                </p>

                <p>
                    <strong>Skills:</strong>
                    <span v-if="student.skills">{{ student.skills }}</span>
                    <span v-else class="text-muted">Not added</span>
                </p>

                <div class="mb-3">
                    <strong>Experience:</strong>
                    <p v-if="student.experience" class="mt-1 mb-0">{{ student.experience }}</p>
                    <span v-else class="text-muted">Not added</span>
                </div>

                <p>
                    <strong>Resume:</strong>
                    <a :href="resumeUrl" target="_blank" class="btn btn-sm btn-outline-primary ms-1">
                        View Resume
                    </a>
                </p>

                <p>
                    <strong>Blacklisted:</strong>
                    <span v-if="student.is_blacklisted" class="badge bg-danger">Yes</span>
                    <span v-else class="badge bg-success">No</span>
                </p>

                <br>

                <div class="d-flex justify-content-center">
                    <router-link to="/student/profile/edit" class="btn btn-primary">
                        Edit Profile
                    </router-link>
                </div>
            </div>
        </div>

        <div v-else class="alert alert-danger">
            Failed to load student profile.
        </div>
    </div>
</template>

<script>
import { getStudentProfile } from "../../services/student";
import { API_BASE_URL } from "../../services/api";

export default {
    data() {
        return {
            student: null,
            loading: true
        };
    },

    computed: {
        resumeUrl() {
            if (!this.student) {
                return "";
            }

            return API_BASE_URL + this.student.resume_url;
        }
    },

    async mounted() {
        try {
            const response = await getStudentProfile();
            this.student = response.data.student;
        } catch (error) {
            console.error("Failed to load student profile", error);
        } finally {
            this.loading = false;
        }
    }
};
</script>