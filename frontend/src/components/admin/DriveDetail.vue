<template>
    <div>
        <h3>Placement Drive Details</h3>

        <div class="card shadow p-4" v-if="drive" >
            <p>
                <b>Title :</b> {{ drive.title }}
            </p>

            <p>
                <b>Company :</b> {{ drive.company_name }}
            </p>

            <p>
                <b>Description :</b> {{ drive.job_description }}
            </p>

            <p>
                <b>Package :</b> {{ drive.salary_package }}
            </p>

            <p>
                <b>Location :</b> {{ drive.job_location }}
            </p>

            <p>
                <b>Deadline :</b> {{ drive.deadline }}
            </p>

            <p>
                <b>Status :</b> {{ drive.status }}
            </p>

            <p>
                <b>Applicants :</b> {{ drive.total_applications }}
            </p>
        </div>
    </div>
</template>

<script>
import { getDrive } from "../../services/admin";

export default {
    data() {
        return {
            drive: null,
        };
    },

    async mounted() {
        const response = await getDrive(
            this.$route.params.id
        );

        this.drive = response.data.drive;
    },
};
</script>