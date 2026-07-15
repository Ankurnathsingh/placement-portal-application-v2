<template>
    <div>
        <h3>Company Profile</h3>

        <div class="card shadow" style="max-width: 600px;">
            <div class="card-header bg-primary text-white">
                <h5 class="mb-0">{{ company.full_name }}</h5>
            </div>

            <div class="card-body">
                <p><strong>ID:</strong> {{ company.id }}</p>
                <p><strong>Email:</strong> {{ company.email }}</p>
                <p><strong>Description:</strong> {{ company.description }}</p>
                <p><strong>Address:</strong> {{ company.address }}</p>

                <p>
                    <strong>Website:</strong>
                    <a :href="company.website" target="_blank" class="btn btn-sm btn-outline-primary ms-2">Visit Website</a>
                </p>

                <p>
                    <strong>Approved:</strong>
                    <span v-if="company.is_approved" class="badge bg-success ms-2">Yes</span>
                    <span v-else class="badge bg-danger ms-2">No</span>
                </p>

                <p>
                    <strong>Blacklisted:</strong>
                    <span v-if="company.is_blacklisted" class="badge bg-danger ms-2">Yes</span>
                    <span v-else class="badge bg-success ms-2">No</span>
                </p>

                <br>

                <div class="d-flex justify-content-center">
                    <RouterLink to="/company/profile/edit" class="btn btn-primary">Edit Profile</RouterLink>
                </div>
            </div>
        </div>
    </div>
</template>


<script setup>

import { ref, onMounted } from "vue";
import { getCompanyProfile } from "../../services/company";

const company = ref({});

const loadCompany = async () => {
    try {
        const response = await getCompanyProfile();
        company.value = response.data.company;
    }
    catch (error) {
        console.log(error);
    }
};

onMounted(loadCompany);

</script>