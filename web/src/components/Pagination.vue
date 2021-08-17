<template>
    <div>
        <v-container>
            <v-row class="text-center d-flex align-center justify-space-around">
                <v-select :items="perPageStepSizes"></v-select>
            </v-row>
        </v-container>
    </div>
</template>
<script lang="ts">
import Vue from "vue";
import { Prop } from "vue-property-decorator";
import Component from "vue-class-component";

@Component({
    name: "Pagination",
})
export default class Pagination extends Vue {
    /**
     * Declares which objects (e.g. plots per page) should be shown per page.
     */
    @Prop({ type: String })
    perPageType!: string;

    /**
     * The maximal number of objects per page.
     */
    @Prop({ type: Number})
    maxPerPage!: number;

    /**
     * Getter for the different number of objects per page options.
     */
    get perPageStepSizes(): string[]{
        return ["6", "8", "10", "20", "All"];
    }

    
}
</script>