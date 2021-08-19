<template>
   <v-container>
        <vue-scroll-snap :horizontal="true">
            <div class="item"></div>
            <div class="item"></div>
        </vue-scroll-snap>       
   </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component } from "vue-property-decorator";
import VueScrollSnap from "vue-scroll-snap";

@Component({
    name: "Configure",
    components: {},
})
export default class Configure extends Vue {
    private array = ['start','center','end']
    onButtonClick(): void {
        console.log("clicked the button")
    }

    
}

</script>

<style scoped>
.container {
    display: flex;
    overflow-x: auto;
}

.item {
    min-height: 500px;
}

.scroll-snap.container {
    height: 500px;
    width: 500px;
}
</style>