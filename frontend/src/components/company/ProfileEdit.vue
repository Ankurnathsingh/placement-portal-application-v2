<template>
    <div>
        <div class="row text-center">
            <h3>Edit Profile</h3>
        </div>

        <form @submit.prevent="saveProfile">
            <div class="card shadow mx-auto" style="max-width: 600px;">
                <div class="card-header bg-primary text-white">
                    <h5 class="mb-0">{{ company.full_name }}</h5>
                    <small class="text-light">
                        You can update any information below. Fields left empty will remain unchanged.
                    </small>
                </div>

                <div class="card-body">
                    <p v-if="errorMessage" class="text-center text-danger">{{ errorMessage }}</p>

                    <div class="mb-3">
                        <input v-model="form.email" type="email" class="form-control" placeholder="Email">
                    </div>

                    <div class="mb-3">
                        <input v-model="form.password" type="password" class="form-control" placeholder="Password">
                    </div>

                    <div class="mb-3">
                        <input v-model="form.website" type="url" class="form-control" placeholder="Website">
                    </div>

                    <div class="mb-3">
                        <input v-model="form.address" type="text" class="form-control" placeholder="Address">
                    </div>

                    <div class="mb-3">
                        <textarea v-model="form.description" class="form-control" placeholder="Brief Description"></textarea>
                    </div>

                    <br>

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
import { useRouter } from "vue-router";
import { getCompanyProfile, updateCompanyProfile } from "../../services/company";

const router = useRouter();
const company = ref({});
const errorMessage = ref("");

const form = ref({
    email: "",
    password: "",
    website: "",
    address: "",
    description: ""
});

const loadCompany = async () => {
    try {
        const response = await getCompanyProfile();
        company.value = response.data.company;
    }
    catch (error) {
        console.log(error);
    }
};

const saveProfile = async () => {
    errorMessage.value = "";

    try {
        await updateCompanyProfile(form.value);
        router.push("/company/profile");
    }
    catch (error) {
        errorMessage.value = error.response?.data?.message || "Unable to update profile";
    }
};

onMounted(loadCompany);
</script>