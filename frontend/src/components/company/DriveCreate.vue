<template>
    <div>
        <div class="row text-center">
            <h3>Create New Placement Drive</h3>
        </div>

        <form @submit.prevent="createDrive">
            <div class="card shadow mx-auto" style="max-width: 600px;">
                <div class="card-header bg-primary text-white">
                    <h5 class="mb-0">New Placement Drive</h5>
                </div>

                <div class="card-body">
                    <div class="mb-3">
                        <input v-model="form.title" type="text" class="form-control" placeholder="Title" required>
                    </div>

                    <div class="mb-3">
                        <textarea v-model="form.job_description" class="form-control" placeholder="Job Description" rows="4" required></textarea>
                    </div>

                    <div class="mb-3">
                        <textarea v-model="form.required_skills" class="form-control" placeholder="Required Skills" rows="2" required></textarea>
                    </div>

                    <div class="mb-3">
                        <input v-model="form.required_experience" type="text" class="form-control" placeholder="Required Experience" required>
                    </div>

                    <div class="mb-3">
                        <input v-model="form.job_location" type="text" class="form-control" placeholder="Job Location" required>
                    </div>

                    <div class="mb-3">
                        <input v-model="form.salary_package" type="text" class="form-control" placeholder="Salary Package" required>
                    </div>

                    <div class="mb-3">
                        <select v-model="form.job_type" class="form-control" required>
                            <option value="Full Time">Full Time</option>
                            <option value="Internship">Internship</option>
                        </select>
                    </div>

                    <div class="mb-3">
                        <input v-model="form.min_cgpa" type="number" step="0.01" class="form-control" placeholder="Minimum CGPA" required>
                    </div>

                    <div class="mb-3">
                        <textarea v-model="form.benefits" class="form-control" placeholder="Benefits" rows="2"></textarea>
                    </div>

                    <div class="mb-3">
                        <input v-model="form.deadline" type="date" class="form-control" required>
                    </div>

                    <p v-if="errorMessage" class="text-danger text-center">{{ errorMessage }}</p>

                    <div class="text-center">
                        <button type="submit" class="btn btn-primary">+ Create</button>
                    </div>
                </div>
            </div>
        </form>
    </div>
</template>

<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { createCompanyDrive } from "../../services/company";

const router = useRouter();
const errorMessage = ref("");

const form = ref({
    title: "",
    job_description: "",
    required_skills: "",
    required_experience: "",
    job_location: "",
    salary_package: "",
    job_type: "Full Time",
    min_cgpa: "",
    benefits: "",
    deadline: ""
});

const createDrive = async () => {
    errorMessage.value = "";

    try {
        await createCompanyDrive(form.value);
        router.push("/company/drives");
    }
    catch (error) {
        errorMessage.value = error.response?.data?.message || "Unable to create placement drive";
    }
};
</script>