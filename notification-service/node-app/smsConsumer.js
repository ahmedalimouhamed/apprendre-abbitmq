const amqp = require('amqplib');

async function main(){
    try{
        const connection = await amqp.connect("amqp://admin:admin@localhost:5672");
        const channel = await connection.createChannel();

        const exchangeName = 'node-notifications';
        const queueName = "node_sms_queue";

        await channel.assertExchange(exchangeName, "direct", {durable: true});
        await channel.assertQueue(queueName, {durable: true});

        const routingKeys = ['sms.info', 'sms.warning', 'sms.error'];

        for (const key of routingKeys){
            await channel.bindQueue(queueName, exchangeName, key);
        }

        console.log("[x] Waiting for SMS messages...");

        channel.consume(queueName, msg => {
            if(msg){
                console.log(`[SMS] Received (${msg.fields.routingKey}): ${msg.content.toString()}`);
                channel.ack(msg);
            }
        });
    }catch(error){
        console.error(error);
    }
}

main();