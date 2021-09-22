<template>
    <div></div>
</template>

<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";

@Component({
    name: "ConfigForm",
})
export default class ConfigForm extends Vue {
    private get exampleConfigData() {
        return {
            name: "language recognition",
        };
    }
}
</script>