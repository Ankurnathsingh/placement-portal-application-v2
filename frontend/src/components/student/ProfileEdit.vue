<template>
    <div>
        <div class="row text-center">
            <h3>Edit Profile</h3>
        </div>

        <div v-if="loading" class="text-center mt-5">
            <div class="spinner-border text-primary"></div>
        </div>

        <form v-else @submit.prevent="updateProfile">
            <div class="card shadow mx-auto" style="max-width: 600px;">
                <div class="card-header bg-primary text-white">
                    <h5 class="mb-0">{{ student.full_name }}</h5>

                    <small class="text-light">
                        You can update any information below. Fields left empty will remain unchanged.
                    </small>
                </div>

                <div class="card-body">
                    <!-- MESSAGE -->
                    <div v-if="message" class="alert" :class="success ? 'alert-success' : 'alert-danger'">
                        {{ message }}
                    </div>

                    <!-- EMAIL -->
                    <div class="mb-3">
                        <input v-model="form.email" type="email" class="form-control" placeholder="Email">
                    </div>

                    <!-- PASSWORD -->
                    <div class="mb-3">
                        <input v-model="form.password" type="password" class="form-control" placeholder="New Password">
                    </div>

                    <!-- ROLL NUMBER -->
                    <div class="mb-3">
                        <input v-model="form.roll_no" type="text" class="form-control" placeholder="Roll Number">
                    </div>

                    <!-- DEPARTMENT -->
                    <div class="mb-3">
                        <input v-model="form.department" type="text" class="form-control" placeholder="Department">
                    </div>

                    <!-- CGPA -->
                    <div class="mb-3">
                        <input v-model="form.cgpa" type="number" step="0.01" min="0" max="10" class="form-control" placeholder="CGPA">
                    </div>

                    <!-- EDUCATION -->
                    <div class="mb-3">
                        <textarea v-model="form.education" class="form-control" rows="3" placeholder="Education"></textarea>
                    </div>

                    <!-- SKILLS -->
                    <div class="mb-3">
                        <textarea v-model="form.skills" class="form-control" rows="3" placeholder="Skills"></textarea>
                    </div>

                    <!-- EXPERIENCE -->
                    <div class="mb-3">
                        <textarea v-model="form.experience" class="form-control" rows="4" placeholder="Experience"></textarea>
                    </div>

                    <!-- RESUME -->
                    <div class="mb-3">
                        <div class="input-group">
                            <label class="btn btn-outline-primary mb-0">
                                Upload Resume
                                <input type="file" hidden accept=".pdf,.doc,.docx" @change="selectResume">
                            </label>

                            <span class="form-control">{{ resumeName }}</span>
                        </div>
                    </div>

                    <br>

                    <div class="d-flex justify-content-center gap-2">
                        <router-link to="/student/profile" class="btn btn-secondary">
                            Cancel
                        </router-link>

                        <button type="submit" class="btn btn-primary" :disabled="submitting">
                            {{ submitting ? "Saving..." : "Save Changes" }}
                        </button>
                    </div>
                </div>
            </div>
        </form>
    </div>
</template>

<script>
import { getStudentProfile, updateStudentProfile } from "../../services/student";

export default {
    data() {
        return {
            student: {},
            loading: true,
            submitting: false,
            message: "",
            success: false,
            resume: null,
            resumeName: "No file selected",

            form: {
                email: "",
                password: "",
                roll_no: "",
                department: "",
                cgpa: "",
                education: "",
                skills: "",
                experience: ""
            }
        };
    },

    async mounted() {
        await this.loadProfile();
    },

    methods: {
        async loadProfile() {
            try {
                const response = await getStudentProfile();
                this.student = response.data.student;

                this.form.email = this.student.email;
                this.form.roll_no = this.student.roll_no;
                this.form.department = this.student.department;
                this.form.cgpa = this.student.cgpa;
                this.form.education = this.student.education || "";
                this.form.skills = this.student.skills || "";
                this.form.experience = this.student.experience || "";
            } catch (error) {
                console.error("Failed to load student profile", error);
            } finally {
                this.loading = false;
            }
        },

        selectResume(event) {
            const file = event.target.files[0];

            if (!file) {
                this.resume = null;
                this.resumeName = "No file selected";
                return;
            }

            this.resume = file;
            this.resumeName = file.name;
        },

        async updateProfile() {
            this.message = "";
            this.success = false;
            this.submitting = true;

            try {
                const formData = new FormData();

                formData.append("email", this.form.email);

                if (this.form.password) {
                    formData.append("password", this.form.password);
                }

                formData.append("roll_no", this.form.roll_no);
                formData.append("department", this.form.department);
                formData.append("cgpa", this.form.cgpa);
                formData.append("education", this.form.education);
                formData.append("skills", this.form.skills);
                formData.append("experience", this.form.experience);

                if (this.resume) {
                    formData.append("resume", this.resume);
                }

                const response = await updateStudentProfile(formData);

                this.message = response.data.message;
                this.success = true;

                setTimeout(() => {
                    this.$router.push("/student/profile");
                }, 800);
            } catch (error) {
                this.message = error.response?.data?.message || "Failed to update profile";
                this.success = false;
            } finally {
                this.submitting = false;
            }
        }
    }
};
</script>