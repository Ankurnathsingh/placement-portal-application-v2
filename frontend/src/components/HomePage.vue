<template>

    <div class="d-flex align-items-center justify-content-center min-vh-100 bg-light">

        <RouterLink to="/signin/admin" class="btn btn-sm btn-outline-secondary admin-button">Admin </RouterLink>


        <div class="card shadow-sm" style="width: 100%; max-width: 800px;">
            <div class="card-body p-4 text-center">

                <h1 class="home-title">Welcome to The TalentHive</h1>


                <p class="text-muted home-description">

                    Connect the right talent with the right opportunities.

                    TalentHive empowers recruiters to discover skilled
                    candidates and helps students find jobs that match
                    their potential.

                </p>


                <div class="d-flex justify-content-center gap-3">

                    <RouterLink to="/signin/company" class="btn btn-primary">Find Talent</RouterLink>
                    <RouterLink to="/signin/student" class="btn btn-outline-primary">Find Jobs</RouterLink>

                </div>

            </div>
        </div>
    </div>
</template>


<script>
export default {
    name: "HomePage"
}
</script>


<style scoped>

.admin-button {
    position: absolute;
    top: 16px;
    right: 16px;
}


.home-title {
    font-size: 2.5rem;
    font-weight: 700;
    color: #333;
}


.home-description {
    font-size: 1.1rem;
}

</style>