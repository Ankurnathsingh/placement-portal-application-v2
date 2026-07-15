<template>
    <div>
        <div class="row text-center">
            <h3>Edit Placement Drive</h3>
        </div>

        <form @submit.prevent="saveDrive">
            <div class="card shadow mx-auto" style="max-width: 600px;">
                <div class="card-header bg-primary text-white">
                    <h5 class="mb-0">{{ drive.title }}</h5>
                    <small class="text-light">You can update any information below.</small>
                </div>

                <div class="card-body">
                    <div class="mb-3">
                        <input v-model="form.title" type="text" class="form-control" placeholder="Title">
                    </div>

                    <div class="mb-3">
                        <textarea v-model="form.job_description" class="form-control" rows="4" placeholder="Job Description"></textarea>
                    </div>

                    <div class="mb-3">
                        <textarea v-model="form.required_skills" class="form-control" placeholder="Required Skills"></textarea>
                    </div>

                    <div class="mb-3">
                        <input v-model="form.required_experience" type="text" class="form-control" placeholder="Required Experience">
                    </div>

                    <div class="mb-3">
                        <input v-model="form.job_location" type="text" class="form-control" placeholder="Job Location">
                    </div>

                    <div class="mb-3">
                        <input v-model="form.salary_package" type="text" class="form-control" placeholder="Salary Package">
                    </div>

                    <div class="mb-3">
                        <select v-model="form.job_type" class="form-control">
                            <option value="Full Time">Full Time</option>
                            <option value="Internship">Internship</option>
                        </select>
                    </div>

                    <div class="mb-3">
                        <input v-model="form.min_cgpa" type="number" step="0.01" class="form-control" placeholder="Minimum CGPA">
                    </div>

                    <div class="mb-3">
                        <textarea v-model="form.benefits" class="form-control" placeholder="Benefits"></textarea>
                    </div>

                    <div class="mb-3">
                        <input v-model="form.deadline" type="date" class="form-control">
                    </div>

                    <p v-if="errorMessage" class="text-danger text-center">{{ errorMessage }}</p>

                    <div class="d-flex justify-content-center">
                        <button type="submit" class="btn btn-primary">Save Changes</button>
                    </div>
                </div>
            </div>
        </form>
    </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { getCompanyDrive, updateCompanyDrive } from "../../services/company";

const route = useRoute();
const router = useRouter();
const drive = ref({});
const errorMessage = ref("");

const form = ref({
    title: "",
    job_description: "",
    required_skills: "",
    required_experience: "",
    job_location: "",
    salary_package: "",
    job_type: "",
    min_cgpa: "",
    benefits: "",
    deadline: ""
});

const loadDrive = async () => {
    try {
        const response = await getCompanyDrive(route.params.id);
        drive.value = response.data.drive;

        form.value = {
            title: drive.value.title,
            job_description: drive.value.job_description,
            required_skills: drive.value.required_skills,
            required_experience: drive.value.required_experience,
            job_location: drive.value.job_location,
            salary_package: drive.value.salary_package,
            job_type: drive.value.job_type,
            min_cgpa: drive.value.min_cgpa,
            benefits: drive.value.benefits || "",
            deadline: drive.value.deadline ? drive.value.deadline.slice(0, 10) : ""
        };
    }
    catch (error) {
        console.log(error);
    }
};

const saveDrive = async () => {
    try {
        await updateCompanyDrive(route.params.id, form.value);
        router.push("/company/drives");
    }
    catch (error) {
        errorMessage.value = error.response?.data?.message || "Unable to update drive";
    }
};

onMounted(loadDrive);
</script>