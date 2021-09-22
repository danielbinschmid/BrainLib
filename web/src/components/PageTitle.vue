<template>
    <div class="titlebar">
        <v-tooltip bottom v-if="backButton">
            <template v-slot:activator="{ on, attrs }">
                <v-btn
                    icon
                    class="mr-3 back-button"
                    v-bind="attrs"
                    v-on="on"
                    @click="$emit('back')"
                >
                    <v-icon>
                        mdi-arrow-left-circle
                    </v-icon>
                </v-btn>
            </template>
            <span>Back</span>
        </v-tooltip>
        <label class="title-label text-h4">
            {{ title }}
        </label>
        <slot/>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import { Prop } from "vue-property-decorator";

/**
 * Component for a page title with an optional back button
 * And a slot for additional components
 */
@Component({
    name: "PageTitle",
})
export default class PageTitle extends Vue {
    /**
     * Title of the Page
     */
    @Prop({default: "", type: String})
    title!: string

    /**
     * Flag if a return button should be displayed
     */
    @Prop({default: false, type: Boolean})
    backButton!: boolean
}
</script>
<style scoped>
.title-label {
    overflow: hidden;
    text-overflow: ellipsis;
    flex-shrink: 0;
}
.titlebar {
    display: flex;
    align-items:center;
}
.back-button {
    margin-left: -8px;
}
</style>