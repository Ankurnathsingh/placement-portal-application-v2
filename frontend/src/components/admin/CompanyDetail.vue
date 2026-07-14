<template>
    <div>
        <h3>Company Details</h3>

        <div class="card shadow p-4" v-if="company">
            <p>
                <b>Name :</b> {{ company.full_name }}
            </p>

            <p>
                <b>Email :</b> {{ company.email }}
            </p>

            <p>
                <b>Website :</b> {{ company.website }}
            </p>

            <p>
                <b>Address :</b> {{ company.address }}
            </p>

            <p>
                <b>Description :</b>
            </p>

            <p>
                {{ company.description }}
            </p>

            <p>
                <b>Status :</b>
                {{ company.status }}
            </p>
        </div>
    </div>
</template>

<script>
import { getCompany } from "../../services/admin";

export default {
    data() {
        return {
            company: null,
        };
    },

    async mounted() {
        const response = await getCompany(
            this.$route.params.id
        );

        this.company = response.data.company;
    },
};
</script>